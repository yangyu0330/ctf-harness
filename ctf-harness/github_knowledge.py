"""Seal provenance once, or verify the curated local GitHub knowledge bundle.

Only 'seal' downloads text from the three pinned public repositories below.
No downloaded program, hook, installer, or challenge is executed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit
from uuid import uuid4

from toolchain import command_status, package_status

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
SKILLS = ROOT / ".agents" / "skills"
SELECTION = BASE / "github-knowledge.selection.json"
LOCK = BASE / "github-knowledge.lock.json"
ALLOWED = {
    "NUSGreyhats/ctf-agent-workstation": "129a7902b0241c20469f21ea544b6973d995556b",
    "K-Dense-AI/scientific-agent-skills": "330c8e764435a731eff571e3efdda70b363d0792",
    "trailofbits/skills": "027bc47a69a276c340717bafdc3708263094b9a4",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def contained(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT) or path == ROOT:
        raise ValueError("Path must stay inside the workspace")
    return path


def fetch(key):
    repo, commit, path = key
    if ALLOWED.get(repo) != commit or path.startswith("/") or ".." in path.split("/"):
        raise ValueError("Source is not in the reviewed pinned allowlist")
    request = urllib.request.Request(f"https://raw.githubusercontent.com/{repo}/{commit}/{path}",
                                     headers={"User-Agent": "ctf-local-knowledge-curation"})
    with urllib.request.urlopen(request, timeout=20) as response:
        data = response.read(512 * 1024 + 1)
    if len(data) > 512 * 1024:
        raise ValueError("Reference exceeded text-size limit")
    data.decode("utf-8")
    return data


def write_new_or_identical(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError("Existing file differs: " + str(path.relative_to(ROOT)))
        return
    with path.open("xb") as output:
        output.write(data)


def seal():
    if LOCK.exists():
        raise ValueError("Lock already exists; verify it instead of silently resealing changes")
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    keys = set()
    for component in selection["components"]:
        if ALLOWED.get(component["repo"]) != component["commit"]:
            raise ValueError("Unexpected repository revision")
        if not re.fullmatch(r"ctf-[a-z0-9-]+", component["name"]):
            raise ValueError("Unexpected skill name")
        keys.add((component["repo"], component["commit"], component["license_path"]))
        for source in component["sources"]:
            keys.add((component["repo"], component["commit"], source["source_path"]))
    ordered = sorted(keys)
    with ThreadPoolExecutor(max_workers=4) as pool:
        contents = dict(zip(ordered, pool.map(fetch, ordered)))
    records = []
    for component in selection["components"]:
        folder = SKILLS / component["name"]
        if not folder.resolve().is_relative_to(SKILLS.resolve()) or not (folder / "SKILL.md").is_file():
            raise ValueError("Missing or misplaced adapted skill")
        license_data = contents[(component["repo"], component["commit"], component["license_path"])]
        write_new_or_identical(folder / "LICENSE", license_data)
        source_lines = []
        source_records = []
        for source in component["sources"]:
            raw = contents[(component["repo"], component["commit"], source["source_path"])]
            installed = contained(source["installed_path"])
            if not installed.is_relative_to(folder.resolve()):
                raise ValueError("Installed source belongs to another component")
            source_records.append({**source, "upstream_sha256": sha(raw),
                                   "installed_sha256": sha(installed.read_bytes())})
            source_lines.append(f"- {source['source_path']}: {source['selection']}")
        notice = (f"Adapted from {component['repo']} by {component['author']}.\n"
                  f"Pinned commit: {component['commit']}\n"
                  f"Source: https://github.com/{component['repo']}/tree/{component['commit']}\n"
                  f"License for this adapted component: {component['license']}; see LICENSE.\n"
                  "Adaptation date: 2026-09-15. Local adapter text and selected references are modified.\n"
                  "Changes:\n" + "\n".join("- " + change for change in component["changes"]) +
                  "\nSelected source material:\n" + "\n".join(source_lines) +
                  "\nThis component's license does not replace licenses of other workspace files.\n")
        write_new_or_identical(folder / "NOTICE.txt", notice.encode("utf-8"))
        files = {}
        for path in sorted(folder.rglob("*")):
            if path.is_symlink():
                raise ValueError("Symlink inside adapted component")
            if path.is_file():
                files[path.relative_to(ROOT).as_posix()] = sha(path.read_bytes())
        records.append({**component, "sources": source_records, "file_sha256": files,
                        "status": "INSTALLED_ADAPTED_SELECTED_TEXT"})
    record = {"schema_version": 1, "sealed_at": datetime.now(timezone.utc).isoformat(),
              "components": records, "selection_sha256": sha(SELECTION.read_bytes()),
              "not_installed": selection["excluded"],
              "scope": "Selected local analysis knowledge; not upstream attack engines or full plugin installs"}
    write_new_or_identical(LOCK, (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    print(json.dumps({"status": "SEALED", "components": len(records),
                      "source_files": sum(len(c["sources"]) for c in records)}))


def verify():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    errors, validated, links = [], [], 0
    if sha(SELECTION.read_bytes()) != lock["selection_sha256"]:
        errors.append("Selection manifest changed since sealing")
    validator = Path.home() / ".codex" / "skills" / ".system" / "skill-creator" / "scripts" / "quick_validate.py"
    for component in lock["components"]:
        for relative, expected in component["file_sha256"].items():
            path = contained(relative)
            if not path.is_file() or sha(path.read_bytes()) != expected:
                errors.append("File differs: " + relative)
                continue
            if path.suffix == ".md":
                for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
                    parsed = urlsplit(target)
                    if parsed.scheme or not parsed.path:
                        continue
                    link = (path.parent / unquote(parsed.path)).resolve()
                    if not link.is_relative_to(ROOT) or not link.is_file():
                        errors.append("Missing local reference: " + relative + " -> " + target)
                    links += 1
        check = subprocess.run([sys.executable, "-X", "utf8", str(validator), str(SKILLS / component["name"])],
                               capture_output=True, timeout=10)
        if check.returncode:
            errors.append("Skill schema failed: " + component["name"])
        else:
            validated.append(component["name"])
    all_packages = package_status()
    packages = {name: all_packages[name] for name in
                ("sympy", "networkx", "hypothesis", "scikit-learn", "numpy", "scipy",
                 "capstone", "pycryptodome", "androguard", "volatility3", "oletools")}
    all_commands = command_status()
    cli = {name: all_commands[name] for name in
           ("tshark", "capinfos", "tcpflow", "mmls", "fls", "icat", "vol", "apktool", "jadx", "zsteg", "sox", "olevba", "pdf-parser.py")}
    test_file = BASE / "runs" / "github-knowledge-tests.xml"
    test_summary = {"status": "NOT_RUN"}
    if test_file.is_file():
        suites = ET.parse(test_file).getroot()
        test_summary = {k: sum(int(s.get(k, "0")) for s in suites.findall("testsuite"))
                        for k in ("tests", "failures", "errors", "skipped")}
        test_summary.update(status="RETAINED_SYNTHETIC_RESULTS", evidence_file=test_file.relative_to(BASE).as_posix(),
                            evidence_sha256=sha(test_file.read_bytes()),
                            test_source_sha256=sha((BASE / "tests" / "test_knowledge_expansion.py").read_bytes()))
    record = {"checked_at": datetime.now(timezone.utc).isoformat(),
              "status": "VERIFIED_FILES_AND_SKILL_SCHEMAS" if not errors else "FAILED",
              "added_skills": len(validated), "validated_skills": validated,
              "references": sum(len(c["sources"]) for c in lock["components"]),
              "local_links_checked": links, "file_count": sum(len(c["file_sha256"]) for c in lock["components"]),
              "python_packages": packages, "external_cli": cli, "synthetic_tests": test_summary,
              "errors": errors, "competition_solve_rate": "NOT_EVALUATED",
              "external_forensic_cli_execution": "NOT_RUN", "platform_submission": "NOT_RUN"}
    destination = BASE / "runs" / ("github-knowledge-verification-" + uuid4().hex[:12] + ".json")
    destination.parent.mkdir(exist_ok=True)
    with destination.open("x", encoding="utf-8") as output:
        output.write(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    record["verification_evidence"] = destination.relative_to(BASE).as_posix()
    (BASE / "github-knowledge-status.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, ensure_ascii=True))
    return 1 if errors else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("seal", "verify"), nargs="?", default="verify")
    arguments = parser.parse_args()
    raise SystemExit(seal() if arguments.mode == "seal" else verify())
