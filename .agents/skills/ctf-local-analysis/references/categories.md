# Category routing for supplied local artifacts

Use the matching row. Category selection is organizational; it does not establish
that every technique in a competition category has an installed specialist tool.
The category link opens the reasoning guide. Read [workflow.md](workflow.md)
first, and use the guide to answer the current question rather than exhaustively
running every available tool. Cloud/blockchain/AI/OSINT share one file; read only
the requested section.

| Category | Useful first evidence | Installed support | Further tool status |
|---|---|---|---|
| [reverse](reverse.md) | File type, architecture, sections, debug info, source/strings with locations | ELF/PE parsers, pyelftools, ctf-dwarf-context | Ghidra and IDA MCP: not configured |
| [binary](binary.md) | Binary format, supplied runtime file identities, core-file metadata, source behavior | Static ELF/PE inspection, evidence hashes | Runtime debugging and GDB MCP: not configured |
| [crypto](crypto.md) | Exact input encoding, mathematical domain, equations, assumptions, independent substitution | SymPy, Z3, bounded integer-linear MCP | SageMath: not configured |
| [forensics](forensics.md) | Original file hash, container format, metadata, timestamps and provenance | ZIP listing without extraction, image/PDF/PCAP metadata | Volatility/DFIR-MCP: not configured |
| [web](web.md) | Provided source, saved HAR method/path/status, browser observations on local fixtures | HAR summary with headers/body/query omitted; local browser CLI if setup status confirms | No remote scanning or automatic probing |
| [misc](misc.md) | File identification, transformations documented byte-for-byte, data structure and units | Hashes, entropy summary, bounded strings, Python libraries | Choose additional tools only for a concrete input |
| [osint](specialties.md) | User-supplied documents, source URL/date and what is directly supported | Case notes and evidence references | No identity discovery or private-data collection |
| [cloud](specialties.md) | Provided configuration, identity-independent resource relationships and declared permissions | Source inspection and evidence notes | No account credential use or live cloud mutations |
| [blockchain](specialties.md) | Provided source, ABI, local data types, arithmetic and stated invariants | Source understanding, SymPy/Z3 | No wallet, transaction or chain interaction |
| [ai](specialties.md) | Provided dataset, model metadata, dimensions, label meaning and evaluation assumptions | Python calculations, scikit-learn preprocessing/evaluation, case evidence | No pretrained-model runtime or accelerator configured |

## Evidence pitfalls

- High byte entropy alone does not establish encryption. It can also reflect compression.
- File offsets, loaded addresses, relative addresses and source lines are different coordinates.
- HAR is already a captured artifact. Analysis does not establish that the same server state exists now.
- PCAP inspection reports captured packet metadata, not a complete application conversation.
- ZIP names are listed as untrusted metadata; the harness does not extract archive members.
- A SAT model satisfies the exact encoded constraints in the stated domain. It does not establish uniqueness or that the translation from the problem was correct.
- Tool availability on PATH does not establish that WSL, Docker, browser or debugger startup succeeds.
