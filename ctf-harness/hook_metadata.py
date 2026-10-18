"""Record only hook metadata, never command arguments, output or transcripts."""
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path


def process(payload: dict, destination: Path) -> dict:
    tool = payload.get("tool_name", "")
    if not isinstance(tool, str) or not tool.startswith("mcp__ctf_local__"):
        return {}
    # Tool names are restricted to identifier characters; arbitrary text is omitted.
    if len(tool) > 120 or any(not (c.isalnum() or c == "_") for c in tool):
        return {}
    session = str(payload.get("session_id", ""))
    record = {"time": datetime.now(timezone.utc).isoformat(), "event": "PostToolUse", "tool": tool, "session_hash": hashlib.sha256(session.encode()).hexdigest()[:16]}
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / f"{uuid.uuid4().hex}.json").open("x", encoding="utf-8") as stream:
        json.dump(record, stream)
    return {}


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        if len(raw) <= 1024 * 1024:
            payload = json.loads(raw)
            if isinstance(payload, dict):
                process(payload, Path(__file__).resolve().parent / "runs" / "hooks")
    except Exception:
        pass  # Audit metadata must not falsely report or veto a completed analysis.
    print("{}")
