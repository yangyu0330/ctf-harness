# 파일 형식·bit-plane·오디오·문서 스트림

Adapted excerpts from [NUSGreyhats/ctf-agent-workstation: skills/forensics/file-repair-and-stego/SKILL.md](https://github.com/NUSGreyhats/ctf-agent-workstation/blob/129a7902b0241c20469f21ea544b6973d995556b/skills/forensics/file-repair-and-stego/SKILL.md).
License: GPL-3.0; see ../LICENSE and ../NOTICE.txt. Read the local SKILL.md first.
Snippets require declared inputs and a suitable runtime; they were not all executed here.

### Magic bytes table

| Format | Magic (hex) |
|--------|-------------|
| PNG | `89 50 4E 47 0D 0A 1A 0A` |
| JPEG | `FF D8 FF` (check EOI and possible trailing data) |
| GIF | `47 49 46 38 (37\|39) 61` |
| BMP | `42 4D` |
| TIFF | `49 49 2A 00` (LE) / `4D 4D 00 2A` (BE) |
| PDF | `25 50 44 46 2D` (`%PDF-`) — locate the final valid EOF marker and trailer |
| ZIP / OOXML | `50 4B 03 04` (central dir at end) |
| RAR | `52 61 72 21 1A 07` |
| 7z | `37 7A BC AF 27 1C` |
| GZIP | `1F 8B` |
| ELF | `7F 45 4C 46` |
| PE | `4D 5A` (`MZ`) |
| OLE/DOC/XLS | `D0 CF 11 E0 A1 B1 1A E1` |
| SQLite | `53 51 4C 69 74 65 20 66 6F 72 6D 61 74 20 33 00` |
| MP4/MOV | `xx xx xx xx 66 74 79 70` (`....ftyp` at offset 4) |
| WAV | `52 49 46 46 .. .. .. .. 57 41 56 45` |
| MP3 | `49 44 33` (`ID3`) |

### zsteg (PNG/BMP only — wrong tool for JPG)

```bash
zsteg -a "$FILE" | tee output/zsteg.txt           # all bit orders/channels
zsteg -e "b1,rgb,lsb,xy" "$FILE" > output/payload.bin   # extract by descriptor
```

Descriptors come from zsteg output: `b<bits>,<channels>,<bit-order>,<scan-order>`.

### Audio spectrogram (WAV/MP3)

Hidden text in the frequency domain is invisible to `strings` but obvious in a spectrogram:

```bash
sox "$FILE" -n spectrogram -o output/spec.png
# inspect output/spec.png — look for text/QR codes/visual patterns
```

## Malicious Office / OLE2 documents

Trip-up: macro source can be removed leaving only compiled p-code (VBA stomping), and the extraction order matters — `olevba` first, fall through to `oledump` then `pcode2code`.

```bash
oleid "$FILE"                                # quick risk summary
olevba --deobf "$FILE" | tee output/olevba.txt   # extract + auto-deobfuscate macros
```

If `olevba` finds no source but `oleid` reports macros exist → VBA-stomped, recover from p-code:

```bash
pcode2code "$FILE" | tee output/pcode.txt
```

For raw stream access (modified macros, embedded objects):

```bash
oledump.py "$FILE"                           # list streams; M/m = macro
oledump.py -s <idx> -v "$FILE"               # decompress and dump VBA stream
oledump.py -s <idx> -d "$FILE" > output/stream_<idx>.bin   # raw bytes
```

## PDF dissection

```bash
pdfid.py "$FILE"                                   # tag summary
pdf-parser.py --search javascript "$FILE"           # find JS objects
pdf-parser.py --search /URI "$FILE"                 # find external URLs
pdf-parser.py --search /EmbeddedFile "$FILE"        # find attachments
pdf-parser.py --object <ID> --filter --raw \
  --dump output/stream_<ID>.bin "$FILE"             # extract+decompress a stream
cpdf -extract-text "$FILE"                          # plain text
cpdf -list-attached-files "$FILE"
```

For decoded JavaScript, look for `eval` of hex-encoded strings, `String.fromCharCode([...])` arrays, and base64 blobs decoded at runtime.
