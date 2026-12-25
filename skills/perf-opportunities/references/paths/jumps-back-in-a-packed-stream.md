# Jumps back in a packed stream

Problem: Read a file that can only be unpacked from front to back, with jumps to earlier places.

Search words: seek, checkpoint, gzip, decompress, snapshot

## Versions

- **A**: a jump back starts again at the beginning
- **B** `lz4-022`: starts of blocks are noted while reading, at least 64 KB apart; a jump goes to the closest note before the target
- **C** `lz4-022`: the same with notes at least 1 MB apart
- **D** `ffmpeg-235`: the last 256 KB of output are kept; a jump further back starts again at the beginning

## Go straight to

- shape: jumps back that stay within the kept output (up to 60 KB): **D** (`ffmpeg-235`). Gain over A 39-505x, B 6.5-7.6x, C 31-40x.
- shape: jumps back to any place: **B** (`lz4-022`). Gain over A 1.81-59x, C 1.81-7.0x, D 1.22-59x.
- shape: front to back only: **A**. Gain over B 0.99-1.01x, C 0.99-1.00x, D 0.99-1.01x.
- Anything else: **B** (`lz4-022`), the best over all measured cases without special needs. Gain over A 0.99-77x.

## Notes

- The blocks must not depend on earlier ones, or a note must also hold what the next block needs.
- Notes also help jumps forward over ground that was read before.
