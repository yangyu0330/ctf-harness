# 선택한 파일 복구와 타임라인

Adapted excerpts from [NUSGreyhats/ctf-agent-workstation: skills/forensics/tsk-disk-recovery/SKILL.md](https://github.com/NUSGreyhats/ctf-agent-workstation/blob/129a7902b0241c20469f21ea544b6973d995556b/skills/forensics/tsk-disk-recovery/SKILL.md).
License: GPL-3.0; see ../LICENSE and ../NOTICE.txt. Read the local SKILL.md first.
Snippets require declared inputs and a suitable runtime; they were not all executed here.

## Recovering files

```bash
mkdir -p output/extracted
# By inode (extract one file)
icat -o $OFFSET "$IMG" <inode> > output/extracted/<filename>

# Bulk recovery — allocated + deleted (-e) or just deleted (omit -e)
mkdir -p output/recovered
tsk_recover -o $OFFSET -e "$IMG" output/recovered

# Inode metadata (timestamps, blocks, NTFS alternate data streams)
istat -o $OFFSET "$IMG" <inode>
```

## Timeline reconstruction

```bash
fls -r -m "/" -o $OFFSET "$IMG" > output/bodyfile.txt
mactime -b output/bodyfile.txt -d > output/timeline.csv
```

The `macb` column shows which timestamps changed: **m**odified, **a**ccessed, metadata-**c**hanged, **b**orn (created).
