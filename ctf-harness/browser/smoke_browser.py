"""Test a pinned Playwright CLI against an exclusively local synthetic page."""
import functools
import http.server
import json
import subprocess
import threading
import uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
LAB = BASE.parent
CLI = BASE / "node_modules" / ".bin" / "playwright-cli.cmd"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    session = "ctf-smoke-" + uuid.uuid4().hex[:8]
    handler = functools.partial(QuietHandler, directory=str(LAB / "fixtures"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 8765), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    outputs = []

    def run(*args):
        result = subprocess.run([str(CLI), "-s=" + session, *args], cwd=BASE, stdin=subprocess.DEVNULL, capture_output=True, timeout=45, creationflags=subprocess.CREATE_NO_WINDOW)
        stdout = result.stdout.decode("utf-8", "replace")
        stderr = result.stderr.decode("utf-8", "replace")
        outputs.append({"command": args[0], "exit_code": result.returncode, "stdout": stdout[:10000], "stderr": stderr[:2000]})
        if result.returncode or "### Error" in stdout:
            raise RuntimeError(stdout + stderr)
        return stdout

    try:
        run("open", "http://127.0.0.1:8765/browser.html", "--config=local.config.json")
        run("eval", "() => document.querySelector('button').click()")
        result = run("eval", "() => document.getElementById('result').textContent")
        assert "LOCAL_UI_OK" in result
        status = {"status": "CONFIRMED_LOCAL_BROWSER", "browser": "Microsoft Edge, isolated headless profile", "session": session, "fixture_only": True}
    finally:
        try:
            run("close")
        finally:
            server.shutdown()
            server.server_close()
    output = LAB / "runs"
    output.mkdir(exist_ok=True)
    (output / f"browser-smoke-{session}.json").write_text(json.dumps({**status, "calls": outputs}, indent=2), encoding="utf-8")
    print(json.dumps(status))


if __name__ == "__main__":
    main()
