# Crc64 of a large value

Problem: Compute a CRC of 64 bits over a block of bytes.

Search words: checksum, pclmul, folding, slicing, carry-less

## Versions

- **A**: one byte in each step, one table
- **B** `redis-116`: three segments side by side, a byte in each step, joined at the end; the rest as in C
- **C** `ffmpeg-111`: 8 bytes in each step, eight tables
- **D** `redis-116` + `ffmpeg-111`: two segments side by side, 8 bytes in each step
- **E** `redis-116` + `ffmpeg-111`: three segments side by side, 8 bytes in each step
- **F** `redis-116` + `ffmpeg-111`: the same, but the factor that joins the segments is worked out again for each block
- **G** `ffmpeg-179`: folded with carry-less products, 16 bytes in each step, one chain; the last 16 through the tables; blocks under 64 bytes as in C. Not if the processor may lack the carry-less product (PCLMULQDQ).
- **H** `ffmpeg-179`: the same with four chains side by side, 64 bytes in each step. Not if the processor may lack the carry-less product (PCLMULQDQ).

## Go straight to

- size: about 16 bytes: **C** (`ffmpeg-111`). Gain over A 1.34-2.9x, B 13-34x, D 7.0-17x, E 13-34x, F 13-34x, G 1.15-1.25x, H 1.25-1.28x.
- size: about 64 bytes: **G** (`ffmpeg-179`). Gain over A 8.8-11x, B 14-21x, C 2.9-6.7x, D 9.3-10x, E 15-19x, F 63-91x, H 0.99-1.08x.
  - If the processor may lack the carry-less product (PCLMULQDQ): **C** (`ffmpeg-111`). Gain over A 1.31-4.0x, B 2.1-7.3x, D 1.38-3.6x, E 2.2-6.6x, F 9.4-32x.
- size: about 256 bytes: **H** (`ffmpeg-179`). Gain over A 22-23x, B 14x, C 5.2-17x, D 6.4-12x, E 9.6-13x, F 48-49x, G 0.97-1.06x.
  - If the processor may lack the carry-less product (PCLMULQDQ):
    - Compiled for plain x86-64: **C** (`ffmpeg-111`). Gain over A 4.2x, B 2.8x, D 1.22x, E 1.84x, F 9.2x.
    - Compiled with AVX-512 allowed: **D** (`redis-116` + `ffmpeg-111`). Gain over A 1.84x, B 1.12x, C 1.39x, E 1.07x, F 3.9x.
- size: 1,024 bytes or more: **H** (`ffmpeg-179`). Gain over A 28-33x, B 10-12x, C 6.5-25x, D 4.0-14x, E 3.5-11x, F 3.5-24x, G 1.19-1.45x.
  - If the processor may lack the carry-less product (PCLMULQDQ): **E** (`redis-116` + `ffmpeg-111`). Gain over A 2.7-8.7x, B 1.09-2.9x, C 1.22-2.6x, D 0.88-1.37x, F 0.99-3.7x. Slower than D in "1024 bytes, time for 1 KB" (compiled for plain x86-64).
- Anything else: **C** (`ffmpeg-111`), the best over all measured cases without special needs. Gain over A 1.29-4.3x.

## Notes

- See the path `checksum-of-more-bytes` for a CRC of 32 bits.
- See the path `crc16-of-a-key` for a CRC of 16 bits, or for keys of a few bytes.
- See the path `checksum-of-fields-that-are-read` if a parser takes fields out of the bytes at the same time.
- See the path `crc-of-a-key-or-a-message` for the CRC-32C, which the processor has an instruction for.
- The factor that joins the segments depends on their length: keep it for lengths that come often. Making it (F) costs more than the whole CRC of a short block, and nothing that counts for a megabyte.
- Compiled for a processor with AVX2, the compiler may turn the eight table reads of C to F into gather instructions, which are slower: look at the code.
- The constants of G and H belong to one polynomial and one order of the bits.
- Here the CRC starts at 0. Another start value goes into the first segment only (B, D, E, F), or is combined with the first 8 bytes (G, H).
