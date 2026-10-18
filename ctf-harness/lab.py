"""Local case management, immutable-by-convention copies, and evidence receipts."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
WORKSPACE = BASE.parent
CATEGORIES = ("reverse", "binary", "crypto", "forensics", "web", "misc", "osint", "cloud", "blockchain", "ai")
KINDS = ("auto", "summary", "strings", "elf", "pe", "disasm", "zip", "apk", "image", "pdf", "office", "har", "pcap")
STATES = ("OBSERVED", "HYPOTHESIS", "FAILED", "BLOCKED", "NOT_RUN", "CONFIRMED_LOCAL", "HISTORICAL")
MAX_IMPORT_BYTES = 512 * 1024 * 1024


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path: Path, data: dict) -> None:
    # Exclusive creation: receipts and manifests never silently replace prior evidence.
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)


def contained(path: Path, root: Path) -> Path:
    resolved = path.resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("Path is outside the allowed local workspace")
    return resolved


def read_record(path: Path, root: Path) -> dict:
    path = contained(path, root)
    if path.stat().st_size > 1024 * 1024:
        raise ValueError("Evidence record exceeds 1 MiB")
    record = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record, dict):
        raise ValueError("Evidence record must be a JSON object")
    return record


def valid_name(name: str) -> str:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", name) or name.upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(10)), *(f"LPT{i}" for i in range(10))}:
        raise ValueError("Use a non-reserved case name: 1-64 lowercase letters, digits, underscore or hyphen")
    return name


class Lab:
    def __init__(self, base: Path = BASE, workspace: Path = WORKSPACE):
        self.base, self.workspace = base.resolve(), workspace.resolve()
        self.cases = contained(self.base / "cases", self.base)

    def case(self, name: str) -> Path:
        case = contained(self.cases / valid_name(name), self.cases)
        if not contained(case / "case.json", case).is_file():
            raise ValueError("Case not found; create it first")
        return case

    def create(self, name: str, category: str = "misc") -> dict:
        valid_name(name)
        if category not in CATEGORIES:
            raise ValueError("Unknown category")
        self.cases.mkdir(parents=True, exist_ok=True)
        case = contained(self.cases / name, self.cases)
        case.mkdir()  # Deliberately fail on an existing case.
        for folder in ("originals", "evidence", "work", "reports"):
            (case / folder).mkdir()
        record = {"name": name, "category": category, "created_at": now(), "scope": "local_artifacts", "platform_submission": "NOT_RUN"}
        write_json(case / "case.json", record)
        (case / "brief.md").write_text(f"# {name}\n\n## 문제 설명\n\n## 제공 자료\n\n## 확인할 질문\n\n## 관찰과 가설\n\n", encoding="utf-8")
        return {**record, "directory": str(case)}

    def list_cases(self) -> list[dict]:
        if not self.cases.exists():
            return []
        results = []
        for directory in sorted(self.cases.iterdir()):
            if directory.is_dir() and not directory.is_symlink():
                try:
                    case = self.case(directory.name)
                    results.append(read_record(case / "case.json", case))
                except (ValueError, OSError):
                    continue
        return results

    def add_artifact(self, name: str, source: str) -> dict:
        case = self.case(name)
        candidate = Path(source)
        source_path = contained(candidate if candidate.is_absolute() else self.workspace / candidate, self.workspace)
        if not source_path.is_file():
            raise ValueError("Import expects one regular file")
        if any(part.lower() in {".git", ".ssh", ".aws", ".codex", ".venv"} for part in source_path.relative_to(self.workspace).parts) or source_path.name.lower() in {".env", "credentials", "kubeconfig"}:
            raise ValueError("Private configuration is not a challenge artifact")
        if source_path.stat().st_size > MAX_IMPORT_BYTES:
            raise ValueError("Import limit is 512 MiB")
        originals = contained(case / "originals", case)
        fd, temporary = tempfile.mkstemp(prefix="import-", suffix=".tmp", dir=originals)
        temporary_path = Path(temporary)
        try:
            hasher, size = hashlib.sha256(), 0
            with os.fdopen(fd, "wb") as output, source_path.open("rb") as incoming:
                while chunk := incoming.read(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_IMPORT_BYTES:
                        raise ValueError("Import grew beyond 512 MiB")
                    hasher.update(chunk)
                    output.write(chunk)
            sha = hasher.hexdigest()
            suffix = source_path.suffix.lower()
            suffix = suffix if re.fullmatch(r"\.[a-z0-9]{1,10}", suffix) else ".bin"
            artifact = sha + suffix
            dest = contained(originals / artifact, originals)
            if dest.exists():
                if digest(dest) != sha:
                    raise ValueError("Existing imported artifact failed its hash check")
            else:
                # Copy exclusively so a concurrent import cannot overwrite another writer.
                with dest.open("xb") as output, temporary_path.open("rb") as incoming:
                    shutil.copyfileobj(incoming, output)
            record = {"record_type": "import", "id": uuid.uuid4().hex, "time": now(), "artifact": artifact, "sha256": sha, "size": size, "source": str(source_path.relative_to(self.workspace)), "source_name": source_path.name}
            write_json(contained(case / "evidence" / (record["id"] + ".json"), case), record)
            return record
        finally:
            temporary_path.unlink(missing_ok=True)

    def artifact_path(self, name: str, artifact: str) -> Path:
        if not re.fullmatch(r"[0-9a-f]{64}\.[a-z0-9]{1,10}", artifact):
            raise ValueError("Use the artifact ID returned by import")
        originals = contained(self.case(name) / "originals", self.case(name))
        path = contained(originals / artifact, originals)
        if not path.is_file() or digest(path) != artifact[:64]:
            raise ValueError("Artifact missing or modified since import")
        return path

    def inspect(self, name: str, artifact: str, kind: str = "auto") -> dict:
        if kind not in KINDS:
            raise ValueError("Unknown analysis kind")
        path = self.artifact_path(name, artifact)
        try:
            proc = subprocess.run([sys.executable, str(BASE / "worker.py"), str(path), kind], stdin=subprocess.DEVNULL, capture_output=True, timeout=30, cwd=BASE, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            if proc.returncode or len(proc.stdout) > 1024 * 1024:
                result = {"status": "FAILED", "reason": "Parser process failed or output limit reached"}
            else:
                result = json.loads(proc.stdout)
        except subprocess.TimeoutExpired:
            result = {"status": "BLOCKED", "reason": "Parser exceeded 30 seconds"}
        if digest(path) != artifact[:64]:
            result = {"status": "FAILED", "reason": "Artifact changed during analysis"}
        record = {"record_type": "analysis", "id": uuid.uuid4().hex, "time": now(), "artifact": artifact, "requested_kind": kind, **result}
        write_json(contained(self.case(name) / "evidence" / (record["id"] + ".json"), self.case(name)), record)
        return record

    def note(self, name: str, text: str, status: str = "HYPOTHESIS", evidence_ids: list[str] | None = None) -> dict:
        if status not in STATES or not 1 <= len(text) <= 4000:
            raise ValueError("Invalid note status or length")
        case = self.case(name)
        refs = evidence_ids or []
        for ref in refs:
            if not re.fullmatch(r"[0-9a-f]{32}", ref) or not contained(case / "evidence" / (ref + ".json"), case).is_file():
                raise ValueError("Evidence reference must exist in this case")
        if status in {"OBSERVED", "CONFIRMED_LOCAL"} and not refs:
            raise ValueError("Observed or locally confirmed notes need an evidence reference")
        record = {"record_type": "note", "id": uuid.uuid4().hex, "time": now(), "status": status, "text": text, "evidence_ids": refs, "verification": "USER_OR_AGENT_ASSERTION"}
        write_json(contained(case / "evidence" / (record["id"] + ".json"), case), record)
        return record

    def evidence(self, name: str, evidence_id: str) -> dict:
        if not re.fullmatch(r"[0-9a-f]{32}", evidence_id):
            raise ValueError("Invalid evidence ID")
        case = self.case(name)
        return read_record(case / "evidence" / (evidence_id + ".json"), case)

    def status(self, name: str) -> dict:
        case = self.case(name)
        records = [read_record(p, case) for p in contained(case / "evidence", case).glob("*.json")]
        records.sort(key=lambda r: (r["time"], r["id"]))
        return {"case": read_record(case / "case.json", case), "artifacts": sorted(p.name for p in contained(case / "originals", case).iterdir() if re.fullmatch(r"[0-9a-f]{64}\.[a-z0-9]{1,10}", p.name))[:100], "evidence_count": len(records), "recent_evidence": [{k: r[k] for k in ("id", "record_type", "time", "status", "artifact") if k in r} for r in records[-30:]], "platform_submission": "NOT_RUN"}

    def add_brief(self, name: str, description: str, question: str) -> dict:
        case = self.case(name)
        if not 1 <= len(description) <= 12000 or not 1 <= len(question) <= 2000:
            raise ValueError("Description must be 1-12000 characters and question 1-2000 characters")
        record = {"record_type": "brief", "id": uuid.uuid4().hex, "time": now(),
                  "description": description, "question": question, "status": "USER_PROVIDED_SCOPE"}
        write_json(contained(case / "evidence" / (record["id"] + ".json"), case), record)
        with contained(case / "brief.md", case).open("a", encoding="utf-8") as stream:
            stream.write(f"\n## 추가 설명 · {record['id']}\n\n{description}\n\n### 확인할 질문\n\n{question}\n")
        return {"id": record["id"], "time": record["time"], "status": record["status"],
                "brief": str(case / "brief.md")}

    def plan(self, name: str) -> dict:
        from parsers import detect
        from toolchain import route
        case = self.case(name)
        case_record = read_record(case / "case.json", case)
        formats = []
        for artifact in sorted(contained(case / "originals", case).iterdir()):
            if artifact.is_file() and re.fullmatch(r"[0-9a-f]{64}\.[a-z0-9]{1,10}", artifact.name):
                with artifact.open("rb") as stream:
                    formats.append(detect(stream.read(16), artifact.suffix))
        result = route(case_record["category"], sorted(set(formats)))
        record = {"record_type": "plan", "id": uuid.uuid4().hex, "time": now(),
                  "status": "CONFIRMED_LOCAL_ROUTING", **result}
        write_json(contained(case / "evidence" / (record["id"] + ".json"), case), record)
        return record

    def compare(self, name: str, first: str, second: str) -> dict:
        first_path, second_path = self.artifact_path(name, first), self.artifact_path(name, second)
        first_data, second_data = first_path.read_bytes(), second_path.read_bytes()
        prefix = 0
        for left, right in zip(first_data, second_data):
            if left != right:
                break
            prefix += 1
        result = {"same_sha256": first[:64] == second[:64], "same_size": len(first_data) == len(second_data),
                  "first_size": len(first_data), "second_size": len(second_data),
                  "common_prefix_bytes": prefix,
                  "first_difference_offset": None if first_data == second_data else prefix}
        record = {"record_type": "comparison", "id": uuid.uuid4().hex, "time": now(),
                  "status": "CONFIRMED_LOCAL_COMPARISON", "first": first, "second": second, **result}
        case = self.case(name)
        write_json(contained(case / "evidence" / (record["id"] + ".json"), case), record)
        return record

    def linear(self, name: str, variables: list[str], constraints: list[dict]) -> dict:
        """Solve a small integer linear system; never parse Python or SMT-LIB code."""
        from z3 import Int, Solver, sat, unsat
        case = self.case(name)
        if not 1 <= len(variables) <= 12 or len(set(variables)) != len(variables) or not all(re.fullmatch(r"[a-z][a-z0-9_]{0,15}", v) for v in variables):
            raise ValueError("Use 1-12 unique variable names")
        if not 1 <= len(constraints) <= 64:
            raise ValueError("Use 1-64 linear constraints")
        values = {v: Int(v) for v in variables}
        solver = Solver()
        solver.set(timeout=1000)
        for value in values.values():
            solver.add(value >= -1000000, value <= 1000000)
        for row in constraints:
            coeff, relation, rhs = row.get("coefficients"), row.get("relation"), row.get("rhs")
            if not isinstance(coeff, dict) or not coeff or not set(coeff).issubset(values) or relation not in ("eq", "le", "ge") or type(rhs) is not int or abs(rhs) > 1000000 or not all(type(x) is int and abs(x) <= 1000000 for x in coeff.values()):
                raise ValueError("Invalid coefficients, relation or rhs")
            expression = sum(values[v] * coefficient for v, coefficient in coeff.items())
            solver.add(expression == rhs if relation == "eq" else expression <= rhs if relation == "le" else expression >= rhs)
        verdict = solver.check()
        solution = {v: solver.model().eval(value, model_completion=True).as_long() for v, value in values.items()} if verdict == sat else None
        result = {"solver_result": "SAT" if verdict == sat else "UNSAT" if verdict == unsat else "UNKNOWN", "solution": solution, "domain": "integers in [-1000000, 1000000]", "uniqueness": "NOT_CHECKED"}
        if solution is not None:
            checks = []
            for row in constraints:
                lhs = sum(solution[v] * c for v, c in row["coefficients"].items())
                rhs, rel = row["rhs"], row["relation"]
                checks.append(lhs == rhs if rel == "eq" else lhs <= rhs if rel == "le" else lhs >= rhs)
            result["substitution_verified"] = all(checks)
        record = {"record_type": "calculation", "id": uuid.uuid4().hex, "time": now(), "status": "CONFIRMED_LOCAL_CALCULATION" if verdict in (sat, unsat) else "BLOCKED", "variables": variables, "constraints": constraints, **result}
        write_json(contained(case / "evidence" / (record["id"] + ".json"), case), record)
        return record

    def report(self, name: str) -> dict:
        case = self.case(name)
        records = [read_record(p, case) for p in sorted(contained(case / "evidence", case).glob("*.json"))]
        records.sort(key=lambda r: (r["time"], r["id"]))
        lines = [f"# {name} — 로컬 분석 기록", "", "플랫폼 제출: NOT_RUN. 이 보고서는 원격 정답 또는 대회 제출 성공을 증명하지 않습니다.", "", "## 문제 분석", "", "문제 설명과 목표는 ../brief.md 참조.", "", "## 자료와 분석 근거", ""]
        for record in records:
            if record["record_type"] == "import":
                lines.append(f'- 원본 사본 `{record["artifact"]}` · {record["size"]} bytes · 근거 `{record["id"]}`')
            elif record["record_type"] == "analysis":
                lines.append(f'- 분석 `{record["requested_kind"]}` · 상태 `{record["status"]}` · [근거](../evidence/{record["id"]}.json)')
            elif record["record_type"] == "calculation":
                lines.append(f'- 정수 선형식 `{record["solver_result"]}` · 상태 `{record["status"]}` · [근거](../evidence/{record["id"]}.json)')
            elif record["record_type"] == "brief":
                lines.append(f'- 문제 범위와 질문 · 상태 `{record["status"]}` · [근거](../evidence/{record["id"]}.json)')
            elif record["record_type"] == "plan":
                lines.append(f'- 분석 계획 `{record["category"]}` · 상태 `{record["status"]}` · [근거](../evidence/{record["id"]}.json)')
            elif record["record_type"] == "comparison":
                lines.append(f'- 원본 비교 · 상태 `{record["status"]}` · 첫 차이 `{record["first_difference_offset"]}` · [근거](../evidence/{record["id"]}.json)')
        lines.extend(["", "## 관찰·가설·실패", ""])
        for record in records:
            if record["record_type"] == "note":
                lines.extend([f'### {record["status"]} · {record["id"]}', "", *["> " + line for line in record["text"].splitlines()], "", "근거: " + ", ".join(record["evidence_ids"]), ""])
        lines.extend(["## 상세 분석 및 계산", "", "work/의 작성 파일과 해당 실행 근거를 연결해 작성하세요. 자동으로 실행 성공을 추정하지 않습니다.", "", "## Flag / 정답 검증", "", "미기록. 로컬 계산 결과, 과거 결과, 원격 결과, 플랫폼 제출 상태를 구분해 작성하세요.", ""])
        path = contained(case / "reports" / f"report-{uuid.uuid4().hex[:12]}.md", case)
        with path.open("x", encoding="utf-8") as stream:
            stream.write("\n".join(lines))
        return {"path": str(path), "records": len(records), "platform_submission": "NOT_RUN"}


def doctor() -> dict:
    from toolchain import command_status, package_status
    return {"python": sys.version.split()[0], "executable": sys.executable,
            "dependencies": package_status(), "external_commands": command_status(),
            "note": "ON_PATH does not establish runtime health. Local parser subprocesses are time-limited, not an OS security sandbox."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    sub.add_parser("list")
    status = sub.add_parser("status")
    status.add_argument("name")
    new = sub.add_parser("new")
    new.add_argument("name")
    new.add_argument("--category", choices=CATEGORIES, default="misc")
    imp = sub.add_parser("import")
    imp.add_argument("name")
    imp.add_argument("source")
    analyze = sub.add_parser("inspect")
    analyze.add_argument("name")
    analyze.add_argument("artifact")
    analyze.add_argument("--kind", choices=KINDS, default="auto")
    brief = sub.add_parser("brief")
    brief.add_argument("name")
    brief.add_argument("description")
    brief.add_argument("question")
    plan = sub.add_parser("plan")
    plan.add_argument("name")
    compare = sub.add_parser("compare")
    compare.add_argument("name")
    compare.add_argument("first")
    compare.add_argument("second")
    note = sub.add_parser("note")
    note.add_argument("name")
    note.add_argument("text")
    note.add_argument("--status", choices=STATES, default="HYPOTHESIS")
    note.add_argument("--evidence", action="append", default=[])
    report = sub.add_parser("report")
    report.add_argument("name")
    args = parser.parse_args()
    lab = Lab()
    try:
        if args.command == "doctor":
            result = doctor()
        elif args.command == "list":
            result = lab.list_cases()
        elif args.command == "new":
            result = lab.create(args.name, args.category)
        elif args.command == "status":
            result = lab.status(args.name)
        elif args.command == "import":
            result = lab.add_artifact(args.name, args.source)
        elif args.command == "inspect":
            result = lab.inspect(args.name, args.artifact, args.kind)
        elif args.command == "brief":
            result = lab.add_brief(args.name, args.description, args.question)
        elif args.command == "plan":
            result = lab.plan(args.name)
        elif args.command == "compare":
            result = lab.compare(args.name, args.first, args.second)
        elif args.command == "note":
            result = lab.note(args.name, args.text, args.status, args.evidence)
        else:
            result = lab.report(args.name)
        print(json.dumps(result, indent=2, ensure_ascii=True))
    except (ValueError, OSError) as exc:
        print(json.dumps({"status": "FAILED", "reason": str(exc)}, ensure_ascii=True))
        raise SystemExit(2)


if __name__ == "__main__":
    main()
