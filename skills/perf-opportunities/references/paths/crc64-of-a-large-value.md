# Crc64 of a large value

Problem: Compute a CRC of 64 bits over a block of bytes.

Search words: checksum, pclmul, folding, slicing, carry-less

## Versions

- **A**: one byte in each step, one table
- **B** `redis-116`: three segments side by side, a byte in each step, joined at the end
- **C** `ffmpeg-111`: 8 bytes in each step, eight tables
- **D** `redis-116` + `ffmpeg-111`: two segments side by side, 8 bytes in each step
- **E** `redis-116` + `ffmpeg-111`: three segments side by side, 8 bytes in each step
- **F** `ffmpeg-179`: 64 bytes in each step, folded with carry-less products; the last 16 through the tables; blocks under 64 bytes as in C. Not if the processor may lack the carry-less product (PCLMULQDQ).

## Go straight to

- size: about 16 bytes: **C** (`ffmpeg-111`). Gain over A 1.33-2.8x, B 13-32x, D 6.9-17x, E 13-33x, F 1.24-1.29x.
- size: about 256 bytes: **F** (`ffmpeg-179`). Gain over A 22-23x, B 14x, C 5.4-17x, D 6.6-12x, E 9.8-13x.
  - If the processor may lack the carry-less product (PCLMULQDQ):
    - Compiled for plain x86-64: **C** (`ffmpeg-111`). Gain over A 4.0x, B 2.7x, D 1.22x, E 1.81x.
    - Compiled with AVX-512 allowed: **D** (`redis-116` + `ffmpeg-111`). Gain over A 1.84x, B 1.12x, C 1.39x, E 1.07x.
- size: 1,024 bytes or more: **F** (`ffmpeg-179`). Gain over A 28-32x, B 10-12x, C 6.7-24x, D 4.0-13x, E 3.5-11x.
  - If the processor may lack the carry-less product (PCLMULQDQ): **E** (`redis-116` + `ffmpeg-111`). Gain over A 2.7-8.7x, B 1.09-2.9x, C 1.20-2.5x, D 0.89-1.36x. Slower than D in "1024 bytes, time for 1 KB" (compiled for plain x86-64).
- Anything else: **E** (`redis-116` + `ffmpeg-111`), the best over all measured cases without special needs. Gain over A 0.09-8.7x. Slower than A in "16 bytes, time for 1 KB" (compiled for plain x86-64).

## Notes

- See the path `checksum-of-more-bytes` for a CRC of 32 bits.
- See the path `crc16-of-a-key` for a CRC of 16 bits, or for keys of a few bytes.
- See the path `checksum-of-fields-that-are-read` if a parser takes fields out of the bytes at the same time.
- The factor that joins the segments depends on their length: keep it for lengths that come often, since making it costs more than the whole CRC of a short block.
- Compiled for a processor with AVX2, the compiler may turn the eight table reads of C into gather instructions, which are slower: look at the code.
- The constants of F belong to one polynomial and one order of the bits.
- Here the CRC starts at 0. Another start value goes into the first segment only (B, D, E), or is combined with the first 8 bytes (F).
