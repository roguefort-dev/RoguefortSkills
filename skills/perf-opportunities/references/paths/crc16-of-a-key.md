# Crc16 of a key

Problem: The CRC-16 with the polynomial x^16 + x^12 + x^5 + 1 of a block of bytes.

Search words: checksum, ccitt, slicing, carry-less

## Versions

- **A**: a table of 256 entries, one byte for each step
- **B** `ffmpeg-111`: four tables, 4 bytes for each step
- **C** `ffmpeg-111`: eight tables, 8 bytes for each step
- **D** `mgba-183`: a table of 65,536 entries, 2 bytes for each step
- **E** `dragonfly-052`: shifts and XOR, 4 bytes for each step
- **F** `dragonfly-052`: shifts and XOR, 8 bytes for each step
- **G** `dragonfly-052`: the same, with the odd bytes as a short word first
- **H** `dragonfly-052`: 8 bytes for each step, the shifts replaced by a carry-less product. Not without carry-less multiplication (PCLMULQDQ).
- **I** `ffmpeg-179`: 16 bytes or more folded with carry-less products. Not without carry-less multiplication (PCLMULQDQ).

## Go straight to

- size: keys of 1 to 8 bytes: **D** (`mgba-183`). Gain over A 1.27-1.36x, B 1.00-1.03x, C 1.20-1.27x, E 1.11-1.19x, F 1.23-1.26x, G 1.32-1.33x, H 1.10x, I 1.08-1.20x.
- size: keys of 8 to 64 bytes: **H** (`dragonfly-052`). Gain over A 3.7-5.3x, B 1.65-2.0x, C 1.33-1.80x, D 2.3-3.1x, E 2.3-2.8x, F 1.63-1.91x, G 1.63-1.88x, I 0.99-1.16x.
  - Without carry-less multiplication (PCLMULQDQ): **C** (`ffmpeg-111`). Gain over A 2.1-3.8x, B 1.01-1.24x, D 1.28-2.3x, E 1.34-1.91x, F 1.01-1.22x, G 1.01-1.22x.
- size: blocks of 1 KB or more: **I** (`ffmpeg-179`). Gain over A 31-35x, B 11-12x, C 7.0-7.7x, D 27-30x, E 14-15x, F 8.5-9.0x, G 8.9-9.5x, H 8.6-9.5x.
  - Without carry-less multiplication (PCLMULQDQ): **C** (`ffmpeg-111`). Gain over A 4.3-4.6x, B 1.48-1.52x, D 3.8-3.9x, E 1.89-2.0x, F 1.17-1.20x, G 1.24-1.27x.
- Anything else: **C** (`ffmpeg-111`), the best over all measured cases without special needs. Gain over A 1.06-4.6x.

## Notes

- See the path `checksum-of-fields-that-are-read` if a parser updates the checksum while it reads.
- See the path `checksum-of-more-bytes` for a CRC-32, or to go on with one over a further block.
- See the path `crc64-of-a-large-value` for a CRC of 64 bits.
- See the path `crc-of-a-key-or-a-message` for the CRC-32C, which the processor has an instruction for.
- The odd bytes as a short word first (G, H, I) are right only for a CRC that starts at 0.
