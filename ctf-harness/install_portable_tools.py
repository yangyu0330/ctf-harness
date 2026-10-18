"""Install only the pinned static-analysis tools in portable-tools.lock.json."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
TOOLS = BASE / "tools"
LOCK = BASE / "portable-tools.lock.json"
MAX_DOWNLOAD = 700 * 1024 * 1024
MAX_EXTRACTED = 1500 * 1024 * 1024


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def download(entry: dict, destination: Path) -> None:
    request = urllib.request.Request(entry["url"], headers={"User-Agent": "ctf-local-portable-tool-installer"})
    size, hasher = 0, hashlib.sha256()
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("xb") as output:
        while chunk := response.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_DOWNLOAD:
                raise ValueError("Download exceeded the fixed size limit")
            hasher.update(chunk)
            output.write(chunk)
    if hasher.hexdigest() != entry["sha256"]:
        raise ValueError("Downloaded file failed its pinned SHA-256 check")


def extract_checked(archive: Path, destination: Path) -> None:
    total = 0
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            normalized = member.filename.replace("\\", "/")
            if normalized.startswith("/") or ".." in normalized.split("/") or ":" in normalized:
                raise ValueError("Archive contains an unsafe extraction path")
            if (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Archive symlinks are not accepted")
            total += member.file_size
            if total > MAX_EXTRACTED:
                raise ValueError("Archive exceeds the fixed extraction limit")
        bundle.extractall(destination)


def main() -> None:
    manifest = json.loads(LOCK.read_text(encoding="utf-8"))
    TOOLS.mkdir(exist_ok=True)
    receipts = []
    for entry in manifest["tools"]:
        destination = TOOLS / f"{entry['name']}-{entry['version']}"
        marker = destination / ".installed.json" if entry["kind"] == "zip" else destination.with_suffix(".installed.json")
        if marker.is_file():
            receipt = json.loads(marker.read_text(encoding="utf-8"))
            if receipt.get("sha256") != entry["sha256"]:
                raise ValueError("Existing installation marker differs from the lock")
            installed = Path(receipt["destination"])
            if entry["kind"] == "file":
                if not installed.is_file() or digest(installed) != entry["sha256"]:
                    raise ValueError("Installed file differs from its pinned hash")
            else:
                for relative, expected_hash in receipt.get("command_sha256", {}).items():
                    candidate = installed / relative
                    if not candidate.is_file() or digest(candidate) != expected_hash:
                        raise ValueError("Installed command differs from its recorded hash")
            receipts.append(receipt)
            continue
        fd, temporary = tempfile.mkstemp(prefix="ctf-tool-", suffix=".download", dir=TOOLS)
        os.close(fd)
        temporary_path = Path(temporary)
        temporary_path.unlink()
        staging = TOOLS / (".staging-" + entry["name"])
        if staging.exists():
            raise ValueError("A prior staging directory needs review: " + str(staging))
        try:
            download(entry, temporary_path)
            if entry["kind"] == "zip":
                staging.mkdir()
                extract_checked(temporary_path, staging)
                found = {path.name.lower() for path in staging.rglob("*") if path.is_file()}
                if not all(name.lower() in found for name in entry["expected_commands"]):
                    raise ValueError("Pinned archive lacks an expected command")
                staging.rename(destination)
            else:
                destination = TOOLS / entry["expected_commands"][0]
                if destination.exists():
                    raise ValueError("Destination already exists without a valid marker")
                temporary_path.replace(destination)
            receipt = {"name": entry["name"], "version": entry["version"], "sha256": entry["sha256"],
                       "source": entry["url"], "installed_at": datetime.now(timezone.utc).isoformat(),
                       "destination": str(destination), "status": "INSTALLED_PINNED_HASH_VERIFIED"}
            if entry["kind"] == "zip":
                receipt["command_sha256"] = {
                    str(path.relative_to(destination)).replace("\\", "/"): digest(path)
                    for expected in entry["expected_commands"]
                    for path in [next(path for path in destination.rglob(expected) if path.is_file())]
                }
            marker.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
            receipts.append(receipt)
        finally:
            temporary_path.unlink(missing_ok=True)
            if staging.exists():
                shutil.rmtree(staging)
    status = {"checked_at": datetime.now(timezone.utc).isoformat(), "status": "INSTALLED_PINNED_PORTABLE_TOOLS",
              "tools": receipts, "live_targets": "NOT_RUN", "platform_submission": "NOT_RUN"}
    (BASE / "portable-tools-status.json").write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status["status"], "tools": [row["name"] for row in receipts]}))


if __name__ == "__main__":
    main()
