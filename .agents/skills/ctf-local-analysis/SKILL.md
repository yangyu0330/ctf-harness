---
name: ctf-local-analysis
description: Analyze supplied local CTF artifacts with category-specific reasoning guides, explicit mathematical and byte-level models, discriminating checks, and evidence-backed writeups. Use for local challenge intake, reversing and binary comprehension, crypto math, forensics, saved web traffic, misc transformations, supplied cloud/blockchain/AI/OSINT materials, and resuming a recorded case.
---

# Local challenge analysis

The installed harness is `ctf-harness/` at the repository root. Read its README
for the CLI and the generated `setup-status.json` for actual integration status.
These are authored analysis guides, not a downloaded competition solver or a
claim of measured solve-rate improvement. They cover local artifact reasoning.

## Load the right knowledge

Read [workflow.md](references/workflow.md), then [categories.md](references/categories.md)
and the one matching guide. Load a second guide only if the evidence crosses
categories. Do not paste every guide into the working context.

- Reverse: [reverse.md](references/reverse.md) — dataflow, inferred types, byte transforms.
- Binary: [binary.md](references/binary.md) — format, ABI context, address coordinates.
- Crypto/math: [crypto.md](references/crypto.md) — domains, exact arithmetic, model checks.
- Forensics: [forensics.md](references/forensics.md) — format layers, time, capture completeness.
- Web: [web.md](references/web.md) — supplied source/HAR and local browser state.
- Misc: [misc.md](references/misc.md) — reversible transformations and data structure.
- Cloud, blockchain, AI, OSINT: [specialties.md](references/specialties.md).
- A concrete reasoning pitfall: [worked-examples.md](references/worked-examples.md).
- Provenance and semantic references: [sources.md](references/sources.md).
- Format- or tool-specific GitHub knowledge: [github-extensions.md](references/github-extensions.md).
  Select one extension after the basic category guide identifies the current gap.

Use the guides to choose the next discriminating observation, not to generate a
long checklist. State the competing explanations and their different predicted
results before a check. If the available evidence cannot distinguish them, say
what is missing. Never invent a result to finish the narrative.

## Start or resume

Use `ctf_local.case_list` and `case_status` if exposed. Actual MCP tool names can
have an `mcp__ctf_local__` prefix. If the MCP has not reloaded, use `lab.py` via
`ctf-harness/.venv/Scripts/python.exe` on Windows; `.venv/bin/python` on Linux.

Find the case and its prior receipts before repeating work. For a new problem,
create a case, use `case_brief_add` to preserve the supplied statement and one
specific question, and import the selected files. `artifact_import` returns a
SHA-256-based artifact ID; retain it for inspection. Then call `analysis_plan`.
It records the category, detected formats, relevant local skills, bounded
parsers, installed Python packages and missing optional commands. Load only the
guide and extension needed for the first concrete question. If the changed MCP
tool list has not reloaded, use `lab.py brief` and `lab.py plan` through the
project virtual environment.

## Analyze with evidence

- `artifact_inspect` performs bounded static inspection and records the original
  file hash. A FAILED or BLOCKED receipt is not a successful analysis.
- `auto` selects a format parser from magic bytes; `summary` shows file metadata.
  `strings` returns a bounded sample with file offsets. Treat strings as clues.
- `disasm` decodes a bounded ELF/PE entrypoint window without executing it.
  `apk` and `office` return bounded structural or macro findings. `pcap` reports
  protocol counts without payloads or stream reassembly.
- `artifact_compare` records hashes, sizes, common prefix length and the first
  differing byte for two imported originals.
- Use `integer_linear_solve` for small mathematical integer constraints. It
  reports one model, its bounded domain, substitution checks, and whether
  uniqueness was checked. Never extend its conclusion to a different model.
- For custom calculations, write the input assumptions and source in `work/`,
  use the installed SymPy/Z3 libraries, and preserve command/output evidence.
  Do not deserialize pickle, execute a downloaded sample, or run a provided
  script as part of automatic intake.
- For source understanding, map inputs, outputs, assumptions and dependencies
  with source locations. Keep unanswered questions explicit. This uses the
  context-building principle reviewed in Trail of Bits' published work; its
  full workflow plugin is not installed here.
- For DWARF-specific work, use the installed `ctf-dwarf-context` skill.

## Record and hand off

Use `observation_add` with HYPOTHESIS, OBSERVED, FAILED, BLOCKED, NOT_RUN,
CONFIRMED_LOCAL or HISTORICAL as appropriate. OBSERVED/CONFIRMED_LOCAL notes need
existing evidence IDs and remain author assertions, not independent proofs.
State the next unresolved question in the case, with evidence supporting it.
`report_write` produces a new Markdown report and never overwrites an older one.

The harness handles local files and calculations. It has no remote attack loop,
generic shell MCP tool, credential discovery or automatic platform submission.
Project routing instructions and hook metadata are not security boundaries.
