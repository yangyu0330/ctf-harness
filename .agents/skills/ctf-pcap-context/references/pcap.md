# 프로토콜 선별과 로컬 객체 추출

Adapted excerpts from [NUSGreyhats/ctf-agent-workstation: skills/forensics/pcap-extraction/SKILL.md](https://github.com/NUSGreyhats/ctf-agent-workstation/blob/129a7902b0241c20469f21ea544b6973d995556b/skills/forensics/pcap-extraction/SKILL.md).
License: GPL-3.0; see ../LICENSE and ../NOTICE.txt. Read the local SKILL.md first.
Snippets require declared inputs and a suitable runtime; they were not all executed here.

## Triage (only run what informs the next step)

```bash
mkdir -p output
PCAP="<path-to-pcap>"
capinfos "$PCAP" | tee output/capture_info.txt
tshark -r "$PCAP" -q -z io,phs | tee output/protocol_hierarchy.txt
```

The protocol hierarchy tells you which recipe below applies. Skip to the matching section — don't enumerate every protocol.

## File carving from a selected protocol

The upstream uses Wireshark export-objects and tcpflow. Select the protocol shown by the hierarchy first.
Use a fresh case work directory and one chosen export; retain errors and object hashes.

```bash
mkdir -p output/http_objects
tshark -r "$PCAP" --export-objects http,output/http_objects
```
