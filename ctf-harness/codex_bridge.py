"""Opt-in Codex subscription bridge. Importing/planning never starts a model.

The controller supplies bounded text. This first adapter does not execute challenge
programs. CLI feature settings are defense in depth, not a certified OS sandbox.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time


ANSWER_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "status": {"type": "string", "enum": ["candidate", "need_text", "blocked", "refused"]},
        "candidate": {"type": "string"},
        "observation": {"type": "string"},
        "hypothesis": {"type": "string"},
        "next_question": {"type": "string"},
        "artifact": {"type": "string"},
        "start_line": {"type": "integer"},
        "evidence_ids": {"type": "array", "items": {"type": "string"}},
    },
}
ANSWER_SCHEMA["required"] = list(ANSWER_SCHEMA["properties"])


def validate_answer(value: dict) -> dict:
    if not isinstance(value, dict) or set(value) != set(ANSWER_SCHEMA["required"]):
        raise ValueError("Unexpected model response fields")
    if value["status"] not in ("candidate", "need_text", "blocked", "refused"):
        raise ValueError("Invalid response status")
    for field in ("candidate", "observation", "hypothesis", "next_question", "artifact"):
        if not isinstance(value[field], str) or len(value[field]) > 4000:
            raise ValueError("Model response text exceeds the contract")
    if type(value["start_line"]) is not int or not 1 <= value["start_line"] <= 10000:
        raise ValueError("Invalid source line")
    refs = value["evidence_ids"]
    if not isinstance(refs, list) or len(refs) > 12 or any(not isinstance(x, str) or len(x) > 128 for x in refs):
        raise ValueError("Invalid evidence references")
    if value["status"] == "candidate" and not value["candidate"]:
        raise ValueError("Empty candidate")
    return value


def command(executable: str, model: dict, schema: Path, output: Path, work: Path) -> list[str]:
    if model["access_program"] not in ("standard", "daybreak_blue"):
        raise ValueError("Unsupported access program")
    if model["model"] not in ("gpt-6-astra", "gpt-6-sol", "gpt-daybreak-blue-latest"):
        raise ValueError("Model must be explicitly registered")
    if model["reasoning_effort"] not in ("low", "medium", "high", "xhigh", "max"):
        raise ValueError("Unsupported reasoning effort")
    args = [executable, "exec", "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
            "--sandbox", "read-only", "--json", "--color", "never", "--cd", str(work),
            "--model", model["model"], "--cyber-access-program", model["access_program"],
            "--output-schema", str(schema), "--output-last-message", str(output)]
    settings = {"approval_policy": "never", "forced_login_method": "chatgpt",
                "model_provider": "openai", "model_reasoning_effort": model["reasoning_effort"],
                "project_doc_max_bytes": 0, "web_search": "disabled"}
    for key, value in settings.items():
        args.extend(["-c", key + "=" + json.dumps(value)])
    for feature in ("shell_tool", "apps", "plugins", "memories", "hooks", "multi_agent", "goals",
                    "browser_use", "browser_use_external", "computer_use", "image_generation", "code_mode_host"):
        args.extend(["--disable", feature])
    return args + ["-"]


def parse_events(text: str) -> dict:
    """Usage is from native completed turns. Cached inputs are a subset of input."""
    totals = {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0}
    turns, invalid_usage, errors, unexpected = 0, False, [], []
    for line in text.splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        if not isinstance(event, dict):
            raise ValueError("Invalid CLI event")
        if event.get("type") == "turn.completed":
            turns += 1
            usage = event.get("usage")
            if not isinstance(usage, dict) or any(type(usage.get(k)) is not int or usage[k] < 0 for k in totals):
                invalid_usage = True
            elif usage["cached_input_tokens"] > usage["input_tokens"]:
                invalid_usage = True
            else:
                for key in totals:
                    totals[key] += usage[key]
        if event.get("type") in ("error", "turn.failed"):
            errors.append(event)
        if event.get("type") in ("item.started", "item.completed"):
            item = event.get("item", {})
            kind = item.get("type")
            if kind and kind not in ("agent_message", "reasoning", "todo_list"):
                unexpected.append(kind)
    known = turns > 0 and not invalid_usage and not errors
    return {"usage": totals if known else None, "usage_source": "CODEX_CLI_TURN_COMPLETED" if known else "UNKNOWN",
            "completed_turns": turns, "errors": errors, "unexpected_items": sorted(set(unexpected)),
            "total_tokens": totals["input_tokens"] + totals["output_tokens"] if known else None,
            "cost": None, "cost_status": "SUBSCRIPTION_USAGE_NOT_API_BILLING"}


class CodexSubscription:
    def __init__(self, execute: bool = False):
        self.execute = execute

    def call(self, prompt: str, model: dict, directory: Path, timeout: int) -> dict:
        if not self.execute:
            raise ValueError("Live execution requires --execute; planning never uses subscription quota")
        executable = shutil.which("codex")
        if not executable:
            raise ValueError("Codex CLI unavailable")
        if not model.get("enabled"):
            raise ValueError("Model profile is disabled pending access confirmation")
        if len(prompt) > 32000:
            raise ValueError("Prompt exceeds the controller limit")
        directory.mkdir(parents=True, exist_ok=False)
        schema, output = directory / "schema.json", directory / "answer.json"
        schema.write_text(json.dumps(ANSWER_SCHEMA), encoding="utf-8")
        (directory / "prompt.txt").write_text(prompt, encoding="utf-8")
        started = time.monotonic()
        # A new temporary directory avoids loading this repository's MCP configuration.
        temp_parent = Path(tempfile.gettempdir()).resolve()
        with tempfile.TemporaryDirectory(prefix="ctf-codex-", dir=temp_parent) as temporary:
            work = Path(temporary).resolve()
            if not work.is_relative_to(temp_parent) or work == temp_parent:
                raise ValueError("Unexpected temporary workspace")
            args = command(executable, model, schema.resolve(), output.resolve(), work)
            flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            timed_out = False
            with (directory / "events.jsonl").open("wb") as stdout, (directory / "stderr.txt").open("wb") as stderr:
                proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
                                        creationflags=flags, cwd=work)
                try:
                    proc.communicate(prompt.encode("utf-8"), timeout=timeout)
                except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
                    if os.name == "nt":
                        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True,
                                       creationflags=flags, timeout=15)
                    else:
                        proc.kill()
                    proc.wait(timeout=15)
                    if isinstance(exc, KeyboardInterrupt):
                        raise
                    timed_out = True
            event_path = directory / "events.jsonl"
            if event_path.stat().st_size > 8 * 1024 * 1024:
                return {"status": "OUTPUT_LIMIT", "usage": None, "total_tokens": None,
                        "elapsed_seconds": time.monotonic() - started}
            try:
                parsed = parse_events(event_path.read_text(encoding="utf-8"))
            except (ValueError, UnicodeError):
                parsed = {"usage": None, "total_tokens": None, "errors": ["Invalid JSONL"], "unexpected_items": []}
            status = "TIMEOUT" if timed_out else "CLI_ERROR" if proc.returncode or parsed["errors"] else "OK"
            if parsed["unexpected_items"]:
                status = "UNEXPECTED_TOOL_ACTIVITY"
            answer = None
            if status == "OK":
                try:
                    if output.stat().st_size > 65536:
                        raise ValueError("Oversized answer")
                    answer = validate_answer(json.loads(output.read_text(encoding="utf-8")))
                except (OSError, ValueError, UnicodeError):
                    status = "INVALID_RESPONSE"
            return {**parsed, "status": status, "answer": answer,
                    "elapsed_seconds": time.monotonic() - started, "returncode": proc.returncode}
