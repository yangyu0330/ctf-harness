"""Summarize installed components and retained verification evidence."""
import hashlib
import json
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from lab import doctor
from configure import TOOLS

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent


def latest(pattern):
    files = sorted((BASE / "runs").glob(pattern), key=lambda path: path.stat().st_mtime)
    if not files:
        return {"status": "NOT_RUN"}
    return {**json.loads(files[-1].read_text(encoding="utf-8")), "evidence_file": str(files[-1].relative_to(BASE))}


def main():
    lock = json.loads((BASE / "sources.lock.json").read_text())
    installed = ROOT / lock["installed_path"] / "SKILL.md"
    assert hashlib.sha256(installed.read_bytes()).hexdigest() == lock["installed_sha256"]
    config = tomllib.loads((ROOT / ".codex" / "config.toml").read_text(encoding="utf-8"))
    assert config["mcp_servers"]["ctf_local"]["enabled"]
    declared = config["mcp_servers"]["ctf_local"]
    assert declared["enabled"] and set(declared["enabled_tools"]) == set(TOOLS)
    suites = ET.parse(BASE / "runs" / "pytest.xml").getroot()
    summary = {key: sum(int(suite.get(key, "0")) for suite in suites.findall("testsuite")) for key in ("tests", "failures", "errors", "skipped")}
    assert summary["tests"] > 0 and summary["failures"] == summary["errors"] == 0
    validator = Path.home() / ".codex" / "skills" / ".system" / "skill-creator" / "scripts" / "quick_validate.py"
    skills = {}
    for skill_file in sorted((ROOT / ".agents" / "skills").glob("*/SKILL.md")):
        name = skill_file.parent.name
        check = subprocess.run([sys.executable, "-X", "utf8", str(validator), str(ROOT / ".agents" / "skills" / name)], capture_output=True, timeout=10)
        assert check.returncode == 0
        skills[name] = "VALIDATED"
    hook_payload = {"tool_name": "mcp__ctf_local__environment_status", "session_id": "synthetic-hook-validation", "tool_input": {}, "tool_response": {"synthetic": True}}
    hook = subprocess.run([sys.executable, str(BASE / "hook_metadata.py")], input=json.dumps(hook_payload).encode(), capture_output=True, timeout=5)
    assert hook.returncode == 0 and json.loads(hook.stdout) == {}
    browser_package = json.loads((BASE / "browser" / "node_modules" / "@playwright" / "cli" / "package.json").read_text())
    mcp, browser = latest("mcp-smoke-*.json"), latest("browser-smoke-*.json")
    assert mcp["status"] == "CONFIRMED_LOCAL_MCP" and browser["status"] == "CONFIRMED_LOCAL_BROWSER"
    toolchain = json.loads((BASE / "toolchain-status.json").read_text(encoding="utf-8"))
    assert toolchain["status"] == "VERIFIED_STATIC_TOOLCHAIN"
    own_files = ["lab.py", "parsers.py", "worker.py", "mcp_server.py", "toolchain.py",
                 "hook_metadata.py", "install_portable_tools.py", "verify_toolchain.py",
                 "portable-tools.lock.json", "tests/test_lab.py"]
    record = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "scope": "Local challenge artifact analysis; synthetic verification only",
        "environment": doctor(),
        "skills": skills,
        "third_party_skill": lock,
        "mcp": {**mcp, "codex_project_config": "DECLARED_ENABLED_AND_STDIO_VERIFIED",
                "current_conversation_hot_reload": "REQUIRES_NEW_TASK_FOR_CHANGED_TOOL_LIST"},
        "browser": {**browser, "cli_version": browser_package["version"]},
        "toolchain": toolchain,
        "tests": {**summary, "evidence_file": "runs/pytest.xml"},
        "hook": {"status": "CONFIGURED_AND_STDIN_TESTED", "real_codex_event": "NOT_VERIFIED", "trust": "Review in Codex /hooks; trust store not modified"},
        "specialist_support": {
            "bounded_entrypoint_disassembly": "CAPSTONE_INSTALLED_AND_TESTED",
            "apk_metadata": "ANDROGUARD_INSTALLED_PARSER_AVAILABLE",
            "office_macro_metadata": "OLETOOLS_INSTALLED_PARSER_AVAILABLE",
            "memory_framework": "VOLATILITY3_PYTHON_INSTALLED_SYMBOLS_IMAGE_SPECIFIC",
            "pcap_protocol_counts": "DPKT_INSTALLED_AND_TESTED",
        },
        "optional_integrations": {
            "pyghidra_mcp": "NOT_CONFIGURED", "ida_pro_mcp": "NOT_CONFIGURED_LICENSE_NOT_CHECKED", "gdb_mcp": "NOT_CONFIGURED", "sagemath": "NOT_CONFIGURED", "volatility_dfir_mcp": "PYTHON_FRAMEWORK_INSTALLED_MCP_NOT_CONFIGURED", "cyberchef_mcp": "NOT_INSTALLED", "boxpwnr_nyu_agents": "NOT_INSTALLED", "ctf_skills_toolkit": "SELECTED_SKILLS_INTEGRATED_FULL_ENGINE_NOT_INSTALLED",
        },
        "existing_wsl": {"distribution": "Ubuntu-24.04-WHS", "status": "BLOCKED", "observed_error": "Wsl/Service/CreateInstance/MountDisk/HCS/ERROR_PATH_NOT_FOUND", "repair_attempted": False},
        "docker_server": {"observed_version": "29.6.2", "used_for_harness": False},
        "verification_scope": {"live_targets": "NOT_RUN", "competition_solve_rate": "NOT_EVALUATED", "platform_submission": "NOT_RUN"},
        "verified_source_hashes": {name: hashlib.sha256((BASE / name).read_bytes()).hexdigest() for name in own_files},
    }
    destination = BASE / "setup-status.json"
    destination.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": "VERIFIED_LOCAL_SETUP", "tests": summary, "skills": len(skills), "mcp_tools": len(TOOLS), "browser": browser["status"], "report": str(destination)}, ensure_ascii=True))


if __name__ == "__main__":
    main()
