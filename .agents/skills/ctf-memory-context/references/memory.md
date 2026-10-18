# OS별 메타데이터 플러그인과 심볼

Adapted excerpts from [NUSGreyhats/ctf-agent-workstation: skills/forensics/volatility3-memdump/SKILL.md](https://github.com/NUSGreyhats/ctf-agent-workstation/blob/129a7902b0241c20469f21ea544b6973d995556b/skills/forensics/volatility3-memdump/SKILL.md).
License: GPL-3.0; see ../LICENSE and ../NOTICE.txt. Read the local SKILL.md first.
Snippets require declared inputs and a suitable runtime; they were not all executed here.

## Vol3 plugin syntax (the namespacing trip-up)

Plugins are dotted-path classes — common ones:

| Goal | Windows | Linux |
|---|---|---|
| Process list | `windows.pslist.PsList` (or just `windows.pslist`) | `linux.pslist.PsList` |
| Process tree | `windows.pstree` | `linux.pstree` |
| Network connections | `windows.netscan`, `windows.netstat` | `linux.sockstat` |
| File listing in memory | `windows.filescan` | `linux.pagecache.Files` |
| Loaded modules | `windows.modules`, `windows.driverscan` | `linux.lsmod` |
| Services | `windows.svcscan` | — |
| Registry hives | `windows.registry.hivelist` | — |
| Open handles | `windows.handles --pid <PID>` | `linux.lsof` |
| DLLs / shared libs | `windows.dlllist --pid <PID>` | `linux.library_list` |



## Symbols

Volatility needs symbols matching the captured kernel. Match the dump's full build banner, not the analyst host's `uname -r`.
Do not interpret a symbol/layer/plugin failure as an empty process list. Query the installed version's help for supported plugin names.
