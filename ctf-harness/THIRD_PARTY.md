# Provenance and licenses

## Installed source component

- Trail of Bits `skills` / `dwarf-expert`
- Source commit: `ce9ae2e2dc2de7ea05f4a8a6e636ccf576f83c79`
- Source: https://github.com/trailofbits/skills/tree/ce9ae2e2dc2de7ea05f4a8a6e636ccf576f83c79/plugins/dwarf-expert
- License: **CC BY-SA 4.0**, applied to the adapted skill component.
- Installed in `.agents/skills/ctf-dwarf-context/` at the repository root.
- The adjacent LICENSE and NOTICE.txt preserve attribution and identify changes.
- `sources.lock.json` contains original and installed SHA-256 values.

The original ctf-local-analysis/ctf-local-browser skills and the Python case/MCP/hook implementation were written
for this workspace. Additional adapted components are listed below. The copied skill's license is not represented as a license
for all pre-existing files or for the entire repository.

## Authored reasoning guides and examples

The expanded `.agents/skills/ctf-local-analysis/references/` guides and
`knowledge_examples.py` were authored for this workspace. They are not a copied
CTF writeup corpus, an installed third-party agent, or a model trained on those
projects. The guides link their primary semantic references in
[sources.md](../.agents/skills/ctf-local-analysis/references/sources.md).
That initial guide expansion did not vendor another upstream implementation.
The separate GitHub expansion below adds selected third-party skill material.

`knowledge-status.json` points to a retained run with source hashes, synthetic
example results and local guide-link checks. Those results do not measure model
behavior on unseen problems or competition solve rate. They are separate from
the installed-component verification in `setup-status.json`.

## Additional GitHub skill material (2026-09-15)

Nine adapted skills and twenty selected reference files were added from:

- NUSGreyhats/ctf-agent-workstation, commit `129a7902b0241c20469f21ea544b6973d995556b`, GPL-3.0: five local artifact-analysis components.
- K-Dense-AI/scientific-agent-skills, commit `330c8e764435a731eff571e3efdda70b363d0792`, MIT: symbolic math, graph algorithms and ML evaluation components.
- trailofbits/skills, commit `027bc47a69a276c340717bafdc3708263094b9a4`, CC-BY-SA-4.0: property-checking component.

Each component retains LICENSE and NOTICE.txt. The notices identify omitted
sections, local scope adaptations and corrected examples. Adapted entrypoint text
is included under the component license. Library licenses mentioned by upstream
are not substituted for the K-Dense repository's MIT license on skill material.

[GITHUB_KNOWLEDGE.md](GITHUB_KNOWLEDGE.md) maps capabilities and runtime limits.
[github-knowledge.lock.json](github-knowledge.lock.json) retains upstream and
installed hashes. The exact original DWARF pin remains unchanged. No additional
remote attack engine or general-execution MCP was installed.

## Installed software dependencies

| Software | Upstream | License |
|---|---|---|
| Playwright CLI / Playwright | https://github.com/microsoft/playwright-cli | Apache-2.0 |
| MCP Python SDK v1 | https://github.com/modelcontextprotocol/python-sdk/tree/v1.x | MIT |
| Z3 | https://github.com/Z3Prover/z3 | MIT |
| SymPy | https://github.com/sympy/sympy | BSD-3-Clause |
| pyelftools | https://github.com/eliben/pyelftools | Public domain / Unlicense |
| pefile | https://github.com/erocarrera/pefile | MIT |
| Pillow | https://github.com/python-pillow/Pillow | MIT-CMU |
| pypdf | https://github.com/py-pdf/pypdf | BSD-3-Clause |
| dpkt | https://github.com/kbandla/dpkt | BSD-3-Clause |
| NetworkX | https://github.com/networkx/networkx | BSD-3-Clause |
| Hypothesis | https://github.com/HypothesisWorks/hypothesis | MPL-2.0 |
| scikit-learn | https://github.com/scikit-learn/scikit-learn | BSD-3-Clause |
| NumPy / SciPy | https://github.com/numpy/numpy and https://github.com/scipy/scipy | BSD-3-Clause; distribution notices also apply |
| Capstone | https://github.com/capstone-engine/capstone | BSD-3-Clause |
| PyCryptodome | https://github.com/Legrandin/pycryptodome | BSD / Public Domain components |
| Androguard | https://github.com/androguard/androguard | Apache-2.0 |
| Volatility 3 | https://github.com/volatilityfoundation/volatility3 | Volatility Software License 1.0 |
| oletools | https://github.com/decalage2/oletools | BSD |
| The Sleuth Kit 4.15.0 | https://github.com/sleuthkit/sleuthkit | Multiple component licenses; bundled notices include CPL-1.0 and IPL-1.0 |
| JADX 1.5.6 | https://github.com/skylot/jadx | Apache-2.0 |
| Apktool 3.0.3 | https://github.com/iBotPeaches/Apktool | Apache-2.0 |

Consult the installed distribution's license for authoritative terms. Dependency
versions and package hashes are retained in `uv.lock` and
`browser/package-lock.json`. The virtual environment and node_modules are not
intended to be committed.

## Reviewed references, not installed engines

https://github.com/trailofbits/codex-config — hook and configuration design.

https://github.com/trailofbits/skills/tree/ce9ae2e2dc2de7ea05f4a8a6e636ccf576f83c79/plugins/audit-context-building — source-context methodology. Its workflow/agent implementation was not copied into a standalone skill.

https://github.com/ljagiello/ctf-skills and
https://github.com/nimosocute/ctf-codex-toolkit — category/workspace comparison.
Their execution scripts, payload collections and integrated agents were not installed.

BoxPwnr, NYU agents, Cybench/Inspect, pyghidra-mcp, ida-pro-mcp, gdb-mcp,
CyberChef-MCP and DFIR-MCP remain research references; see setup-status.json.
