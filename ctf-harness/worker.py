"""Only fixed artifact parsers run here; the parent imposes a time/output limit."""
import json
import sys
from pathlib import Path

from parsers import inspect

if __name__ == "__main__":
    try:
        result = {"status": "CONFIRMED_LOCAL_ANALYSIS", "analysis": inspect(Path(sys.argv[1]), sys.argv[2])}
    except Exception as exc:
        # Parser diagnostics may contain artifact content; keep exception text out of automatic logs.
        result = {"status": "FAILED", "error_type": type(exc).__name__, "reason": "Parser rejected the artifact or hit a format/size limit."}
    print(json.dumps(result, ensure_ascii=True))
