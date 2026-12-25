# Checksum of more bytes

Problem: Go on with a CRC-32 over the bytes of a further block.

Search words: slicing, carry-less, pclmul

## Versions

- **A**: one table look-up for each byte
- **B** `ffmpeg-111`: eight tables, eight bytes in each step
- **C** `ffmpeg-179`: four vectors folded over 64 bytes at a time with products without carries, then reduced; short rests with the tables. Not if the processor has no instruction for products without carries.

## Go straight to

- size: any from 64 bytes: **C** (`ffmpeg-179`). Gain over A 13-32x, B 2.9-24x.
  - If the processor has no instruction for products without carries: **B** (`ffmpeg-111`). Gain over A 1.35-4.4x.

## Notes

- See the path `checksum-of-joined-blocks` if the checksum of the further block is known already.
- See the path `checksum-of-fields-that-are-read` if a parser takes fields out of the bytes at the same time.
- See the path `crc16-of-a-key` for a CRC of 16 bits, or for keys of a few bytes.
- See the path `crc64-of-a-large-value` for a CRC of 64 bits.
- See the path `crc-of-a-key-or-a-message` for the CRC-32C, which the processor has an instruction for.
- The tables and the constants of C fit one polynomial only.
