"""Fetch a reviewed, pinned DWARF reference skill with attribution and file hashes."""
import hashlib
import json
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
COMMIT = "ce9ae2e2dc2de7ea05f4a8a6e636ccf576f83c79"
PREFIX = f"https://raw.githubusercontent.com/trailofbits/skills/{COMMIT}/"


def download(path: str) -> bytes:
    with urllib.request.urlopen(PREFIX + path, timeout=30) as response:
        data = response.read(2 * 1024 * 1024 + 1)
    if len(data) > 2 * 1024 * 1024:
        raise ValueError("Unexpectedly large reference")
    return data


def main():
    original = download("plugins/dwarf-expert/skills/dwarf-expert/SKILL.md")
    license_data = download("LICENSE")
    text = original.decode("utf-8")
    text = text.replace("name: dwarf-expert", "name: ctf-dwarf-context", 1)
    text = "\n".join(line for line in text.split("\n") if not line.startswith(("effort:", "allowed-tools:")))
    installed = text.encode("utf-8")
    target = ROOT / ".agents" / "skills" / "ctf-dwarf-context"
    target.mkdir(parents=True, exist_ok=True)
    notice = f"Adapted from Trail of Bits skills, dwarf-expert.\nSource: https://github.com/trailofbits/skills/tree/{COMMIT}/plugins/dwarf-expert\nLicense: CC BY-SA 4.0; see LICENSE.\nModifications: renamed to ctf-dwarf-context; removed host-specific effort and allowed-tools metadata. Analysis text unchanged.\n"
    for name, data in (("SKILL.md", installed), ("LICENSE", license_data), ("NOTICE.txt", notice.encode())):
        destination = target / name
        if destination.exists():
            if destination.read_bytes() != data:
                raise ValueError(f"Existing reference differs: {destination.name}")
        else:
            destination.write_bytes(data)
    record = {"repository": "https://github.com/trailofbits/skills", "commit": COMMIT, "component": "dwarf-expert", "license": "CC-BY-SA-4.0", "upstream_sha256": hashlib.sha256(original).hexdigest(), "installed_sha256": hashlib.sha256(installed).hexdigest(), "license_sha256": hashlib.sha256(license_data).hexdigest(), "status": "INSTALLED_ADAPTED", "installed_path": str(target.relative_to(ROOT))}
    manifest = BASE / "sources.lock.json"
    encoded = json.dumps(record, indent=2) + "\n"
    if manifest.exists() and manifest.read_text() != encoded:
        raise ValueError("Source lock already exists and differs")
    manifest.write_text(encoded)
    print(json.dumps(record))


if __name__ == "__main__":
    main()
