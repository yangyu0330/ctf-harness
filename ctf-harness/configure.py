"""Install only this project's MCP and metadata hook configuration."""
import json
import sys
import tomllib
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
TOOLS = ["environment_status", "case_list", "case_create", "case_status", "case_brief_add", "analysis_plan", "artifact_import", "artifact_inspect", "artifact_compare", "observation_add", "evidence_read", "integer_linear_solve", "report_write", "harness_prepare", "harness_record", "harness_resume", "artifact_text"]


def main():
    executable = BASE / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    if not executable.is_file():
        raise SystemExit("Create the project environment with uv sync --locked first")
    quote = lambda value: json.dumps(str(value), ensure_ascii=False)
    hook_command = f'"{executable}" "{BASE / "hook_metadata.py"}"'
    text = "\n".join([
        "# Generated for this workspace only. Global settings are not modified.",
        "[mcp_servers.ctf_local]",
        f"command = {quote(executable)}",
        f"args = [{quote(BASE / 'mcp_server.py')}]",
        f"cwd = {quote(BASE)}",
        "startup_timeout_sec = 30",
        "tool_timeout_sec = 45",
        "enabled = true",
        "enabled_tools = " + json.dumps(TOOLS),
        "", "[features]", "hooks = true", "",
        "[[hooks.PostToolUse]]", 'matcher = "^mcp__ctf_local__.*$"',
        "[[hooks.PostToolUse.hooks]]", 'type = "command"',
        f"command = {quote(hook_command)}",
        f"command_windows = {quote(hook_command)}",
        "timeout = 3", "",
    ])
    tomllib.loads(text)
    directory = ROOT / ".codex"
    directory.mkdir(exist_ok=True)
    destination = directory / "config.toml"
    if destination.exists():
        if destination.read_text(encoding="utf-8") != text:
            raise SystemExit("Existing project config differs; merge it deliberately rather than overwriting")
    else:
        destination.write_text(text, encoding="utf-8")
    print(json.dumps({"status": "CONFIGURED", "path": str(destination), "global_config_changed": False}, ensure_ascii=True))


if __name__ == "__main__":
    main()
