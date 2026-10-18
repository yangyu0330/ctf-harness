"""Probe fixed, non-artifact version/help commands for the local CTF toolchain."""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from toolchain import command_status

BASE = Path(__file__).resolve().parent


def run(arguments: list[str]) -> dict:
    try:
        result = subprocess.run(arguments, cwd=BASE, stdin=subprocess.DEVNULL, capture_output=True,
                                timeout=30, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        combined = (result.stdout + result.stderr).decode("utf-8", "replace").strip()
        return {"status": "PROBED" if result.returncode == 0 else "PROBE_FAILED",
                "exit_code": result.returncode, "output": combined[:500]}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "PROBE_FAILED", "error_type": type(exc).__name__}


def main() -> None:
    commands = command_status()
    probes = {}
    for name in ("mmls", "fls", "icat", "vol", "olevba"):
        entry = commands[name]
        probes[name] = {**entry, **(run([entry["path"], "-V" if name in {"mmls", "fls", "icat"} else "--help"])
                                     if entry["path"] else {"status": "NOT_AVAILABLE"})}
    jadx = commands["jadx"]
    java = commands["java"]
    if jadx["path"] and java["path"]:
        library = Path(jadx["path"]).parent.parent / "lib" / "jadx-1.5.6-all.jar"
        probes["jadx"] = {**jadx, **run([java["path"], "-cp", str(library), "jadx.cli.JadxCLI", "--version"])}
    else:
        probes["jadx"] = {**jadx, "status": "NOT_AVAILABLE"}
    apktool = commands["apktool"]
    probes["apktool"] = {**apktool, **(run([java["path"], "-jar", apktool["path"], "--version"])
                                           if apktool["path"] and java["path"] else {"status": "NOT_AVAILABLE"})}
    required = ("mmls", "fls", "icat", "vol", "olevba", "jadx", "apktool")
    success = all(probes[name]["status"] == "PROBED" for name in required)
    record = {"checked_at": datetime.now(timezone.utc).isoformat(),
              "status": "VERIFIED_STATIC_TOOLCHAIN" if success else "INCOMPLETE",
              "probes": probes, "artifact_execution": "NOT_RUN", "live_targets": "NOT_RUN",
              "platform_submission": "NOT_RUN"}
    (BASE / "toolchain-status.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(record, ensure_ascii=True))
    raise SystemExit(0 if success else 1)


if __name__ == "__main__":
    main()
