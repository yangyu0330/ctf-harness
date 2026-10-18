"""Deterministic skill and local-tool routing for the CTF harness."""
from __future__ import annotations

import importlib.metadata
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent

PACKAGES = (
    "mcp", "pyelftools", "pefile", "pillow", "pypdf", "dpkt", "sympy",
    "z3-solver", "networkx", "hypothesis", "scikit-learn", "numpy", "scipy",
    "capstone", "pycryptodome", "androguard", "volatility3", "oletools",
)

COMMANDS = {
    "docker": (), "wsl": (), "java": (), "gdb": (), "sage": (),
    "tshark": (), "capinfos": (), "tcpflow": (), "mmls": (), "fls": (),
    "icat": (), "vol": ("vol.exe",), "vol.py": ("vol.exe",), "apktool": (), "jadx": (),
    "androguard": ("androguard.exe",), "zsteg": (), "sox": (),
    "olevba": ("olevba.exe",), "pdf-parser.py": (),
}

ROUTES = {
    "reverse": {
        "guide": ".agents/skills/ctf-local-analysis/references/reverse.md",
        "skills": ["ctf-local-analysis", "ctf-dwarf-context", "ctf-property-checks"],
        "parsers": ["summary", "strings", "elf", "pe", "disasm"],
        "packages": ["pyelftools", "pefile", "capstone"],
        "commands": ["gdb"],
    },
    "binary": {
        "guide": ".agents/skills/ctf-local-analysis/references/binary.md",
        "skills": ["ctf-local-analysis", "ctf-dwarf-context", "ctf-property-checks"],
        "parsers": ["summary", "strings", "elf", "pe", "disasm"],
        "packages": ["pyelftools", "pefile", "capstone"],
        "commands": ["gdb"],
    },
    "crypto": {
        "guide": ".agents/skills/ctf-local-analysis/references/crypto.md",
        "skills": ["ctf-local-analysis", "ctf-symbolic-math", "ctf-property-checks"],
        "parsers": ["summary", "strings"],
        "packages": ["sympy", "z3-solver", "pycryptodome"],
        "commands": ["sage"],
    },
    "forensics": {
        "guide": ".agents/skills/ctf-local-analysis/references/forensics.md",
        "skills": ["ctf-local-analysis", "ctf-file-formats", "ctf-pcap-context", "ctf-disk-context", "ctf-memory-context"],
        "parsers": ["auto", "strings", "zip", "image", "pdf", "office", "pcap"],
        "packages": ["pillow", "pypdf", "dpkt", "oletools", "volatility3"],
        "commands": ["tshark", "mmls", "fls", "icat", "vol"],
    },
    "web": {
        "guide": ".agents/skills/ctf-local-analysis/references/web.md",
        "skills": ["ctf-local-analysis", "ctf-local-browser", "ctf-property-checks"],
        "parsers": ["summary", "strings", "har"],
        "packages": ["mcp"],
        "commands": [],
    },
    "misc": {
        "guide": ".agents/skills/ctf-local-analysis/references/misc.md",
        "skills": ["ctf-local-analysis", "ctf-file-formats", "ctf-graph-analysis", "ctf-property-checks"],
        "parsers": ["auto", "summary", "strings", "zip", "image", "pdf"],
        "packages": ["networkx", "hypothesis"],
        "commands": [],
    },
    "osint": {
        "guide": ".agents/skills/ctf-local-analysis/references/specialties.md",
        "skills": ["ctf-local-analysis", "ctf-graph-analysis"],
        "parsers": ["summary", "strings", "image", "pdf", "har"],
        "packages": ["networkx", "pillow", "pypdf"],
        "commands": [],
    },
    "cloud": {
        "guide": ".agents/skills/ctf-local-analysis/references/specialties.md",
        "skills": ["ctf-local-analysis", "ctf-graph-analysis", "ctf-property-checks"],
        "parsers": ["summary", "strings", "zip", "har"],
        "packages": ["networkx", "hypothesis"],
        "commands": [],
    },
    "blockchain": {
        "guide": ".agents/skills/ctf-local-analysis/references/specialties.md",
        "skills": ["ctf-local-analysis", "ctf-symbolic-math", "ctf-property-checks"],
        "parsers": ["summary", "strings"],
        "packages": ["sympy", "z3-solver", "hypothesis"],
        "commands": [],
    },
    "ai": {
        "guide": ".agents/skills/ctf-local-analysis/references/specialties.md",
        "skills": ["ctf-local-analysis", "ctf-ml-evaluation", "ctf-property-checks"],
        "parsers": ["summary", "strings", "zip", "image"],
        "packages": ["scikit-learn", "numpy", "scipy", "hypothesis"],
        "commands": [],
    },
}

FORMAT_ROUTES = {
    "apk": {"skills": ["ctf-apk-context"], "parsers": ["apk"],
            "packages": ["androguard"], "commands": ["androguard"]},
    "office": {"skills": ["ctf-file-formats"], "parsers": ["office"],
               "packages": ["oletools"], "commands": ["olevba"]},
    "pcap": {"skills": ["ctf-pcap-context"], "parsers": ["pcap"],
             "packages": ["dpkt"], "commands": ["tshark"]},
    "image": {"skills": ["ctf-file-formats"], "parsers": ["image"],
              "packages": ["pillow"], "commands": []},
    "pdf": {"skills": ["ctf-file-formats"], "parsers": ["pdf"],
            "packages": ["pypdf"], "commands": []},
    "elf": {"skills": ["ctf-dwarf-context"], "parsers": ["elf", "disasm"],
            "packages": ["pyelftools", "capstone"], "commands": ["gdb"]},
    "pe": {"skills": ["ctf-dwarf-context"], "parsers": ["pe", "disasm"],
           "packages": ["pefile", "capstone"], "commands": ["gdb"]},
}


def package_status() -> dict:
    result = {}
    for name in PACKAGES:
        try:
            result[name] = {"status": "INSTALLED", "version": importlib.metadata.version(name)}
        except importlib.metadata.PackageNotFoundError:
            result[name] = {"status": "MISSING"}
    return result


def command_status() -> dict:
    result = {}
    script_folder = BASE / ".venv" / ("Scripts" if __import__("os").name == "nt" else "bin")
    for name, local_names in COMMANDS.items():
        location = shutil.which(name)
        source = "PATH" if location else None
        if location is None:
            for local_name in local_names:
                candidate = script_folder / local_name
                if candidate.is_file():
                    location, source = str(candidate), "PROJECT_VENV"
                    break
        if location is None and (BASE / "tools").is_dir():
            expected = {"mmls": "mmls.exe", "fls": "fls.exe", "icat": "icat.exe",
                        "jadx": "jadx.bat", "apktool": "apktool_3.0.3.jar"}.get(name)
            if expected:
                candidate = next((path for path in (BASE / "tools").rglob(expected) if path.is_file()), None)
                if candidate is not None:
                    location, source = str(candidate), "PROJECT_TOOLS"
        result[name] = {"status": "AVAILABLE" if location else "NOT_AVAILABLE", "path": location, "source": source}
    return result


def route(category: str, artifact_formats: list[str] | None = None, focus: str = "auto") -> dict:
    from profiles import normalize_category, profile
    category = normalize_category(category)
    packages, commands = package_status(), command_status()
    selected = ROUTES[category]
    formats = artifact_formats or []
    merge = lambda key: list(dict.fromkeys(selected[key] + [value for fmt in formats for value in FORMAT_ROUTES.get(fmt, {}).get(key, [])]))
    skill_names, parsers = merge("skills"), merge("parsers")
    package_names, command_names = merge("packages"), merge("commands")
    skills = []
    for name in skill_names:
        path = ROOT / ".agents" / "skills" / name / "SKILL.md"
        skills.append({"name": name, "path": str(path), "status": "AVAILABLE" if path.is_file() else "MISSING"})
    return {
        "category": category,
        "domain_harness": profile(category, focus, formats),
        "artifact_formats": formats,
        "guide": {"path": str(ROOT / selected["guide"]),
                  "status": "AVAILABLE" if (ROOT / selected["guide"]).is_file() else "MISSING"},
        "skills": skills,
        "static_parsers": parsers,
        "python_packages": {name: packages[name] for name in package_names},
        "specialist_commands": {name: commands[name] for name in command_names},
        "workflow": [
            "Inspect retained case evidence and imported hashes",
            "Write one concrete question and competing explanations",
            "Run the smallest local observation that distinguishes them",
            "Record failed assumptions and verify any candidate forward",
            "Create a versioned evidence report",
        ],
        "scope": "Local artifact analysis and evidence routing; no remote interaction or platform submission",
    }
