# Repeat short pattern

Problem: Fill a stretch of memory by repeating the 1 to 16 bytes just before it, as a decompressor does when source and target overlap.

Search words: lz77, overlapping copy, memset, pattern fill

## Versions

- **A**: byte by byte
- **B** `lz4-001`: what is there is copied, twice as much each time
- **C** `zstd-038`: eight bytes with the help of two small tables, after which source and target are 8 bytes apart. Not if nothing may be written behind the end, not even a few bytes that are overwritten later.
- **D** `snappy-009`: the first 16 bytes one by one, then blocks of 16 from a multiple of the distance. Not if nothing may be written behind the end, not even a few bytes that are overwritten later.
- **E** `lz4-046`: blocks of 8 from the start of the pattern until the distance has doubled to 8, then plain steps. Not if nothing may be written behind the end, not even a few bytes that are overwritten later.
- **F** `lz4-046`: for 1, 2 and 4 bytes a register filled with the pattern, for the others steps of a multiple of the distance. Not if nothing may be written behind the end, not even a few bytes that are overwritten later.
- **G** `libdeflate-039`: one word is loaded once and stored at steps of the distance. Not if nothing may be written behind the end, not even a few bytes that are overwritten later.
- **H** `lz4-046`: a shuffle spreads the pattern over 16 bytes, and a second one turns it for the next 16. Not if the processor has no byte shuffle (SSSE3). Not if nothing may be written behind the end, not even a few bytes that are overwritten later.
- **I** `lz4-046`: a shuffle spreads the pattern over 16 bytes, stored at steps of whole periods; the step comes from a division. Not if the processor has no byte shuffle (SSSE3). Not if nothing may be written behind the end, not even a few bytes that are overwritten later.
- **J** `lz4-046` + `dolphin-065`: the same, the step comes from a table. Not if the processor has no byte shuffle (SSSE3). Not if nothing may be written behind the end, not even a few bytes that are overwritten later.

## Go straight to

- size: about 6 bytes: **G** (`libdeflate-039`). Gain over A 0.99-1.53x, B 1.35-2.5x, C 0.97-1.11x, D 1.08-1.65x, E 1.00-2.4x, F 1.00-1.33x, H 1.07-1.48x, I 1.07-1.47x, J 1.07-1.47x.
  - If nothing may be written behind the end, not even a few bytes that are overwritten later: **A**. Gain over B 1.06-2.3x.
- size: about 40 bytes: **I** (`lz4-046`). Gain over A 1.65-4.0x, B 1.70-3.4x, C 1.25-3.1x, D 1.38-2.0x, E 1.25-3.5x, F 1.04-2.7x, G 0.98-2.7x, H 0.92-1.06x, J 0.88-1.00x. Slower than J in "about 40 bytes, distance 9 to 16" (compiled for plain x86-64).
  - If the processor has no byte shuffle (SSSE3): **F** (`lz4-046`). Gain over A 0.68-3.6x, B 0.76-2.8x, C 1.00-2.9x, D 0.57-1.81x, E 1.00-3.3x, G 0.83-1.77x. Slower than A in "about 40 bytes, distance 9 to 16" (compiled for plain x86-64), B in "about 40 bytes, distance 9 to 16" (compiled for plain x86-64), D in "about 40 bytes, distance 9 to 16" (compiled for plain x86-64), G in "about 40 bytes, distance 3, 5, 6 or 7" (compiled with AVX-512).
    - If nothing may be written behind the end, not even a few bytes that are overwritten later: **A**. Gain over B 0.69-1.44x. Slower than B in "about 40 bytes, distance 1" (compiled for plain x86-64).
- size: about 600 bytes: **I** (`lz4-046`). Gain over A 6.7-47x, B 1.56-2.6x, C 1.42-17x, D 7.7-10x, E 1.48-17x, F 0.94-14x, G 1.43-14x, H 1.13-1.40x, J 0.91-0.97x.
  - If the processor has no byte shuffle (SSSE3): **B** (`lz4-001`). Gain over A 3.5-22x, C 0.73-7.4x, D 3.8-6.3x, E 0.80-7.4x, F 0.45-7.3x, G 0.79-7.4x. Slower than C in "about 600 bytes, distance 2 or 4" (compiled with AVX-512), E in "about 600 bytes, distance 2 or 4" (compiled with AVX-512), F in "about 600 bytes, distance 1" (compiled with AVX-512), G in "about 600 bytes, distance 3, 5, 6 or 7" (compiled with AVX-512).
- Anything else: **B** (`lz4-001`), the best over all measured cases without special needs. Gain over A 0.43-22x. Slower than A in "about 6 bytes, distance 1 to 7" (compiled with AVX-512).

## Notes

- See the path `text-that-refers-to-its-parts-twice` if the text is a tree of parts that are used several times.
- All but A and B write up to 15 bytes behind the end, and some read there, so the last bytes of a buffer need one of these two.
- A distance of 0 or one that reaches before the start of the output has to be refused before. Some of the loops would never end with distance 0.
- C, F and G are for distances below 8; from 8 on they copy 8 bytes at a time here.
- For a run of one value with a length that is known to the compiler, use the fill of the library with this constant: it was as fast as four stores of 16 bytes.
- Without a byte shuffle and with about 600 bytes, F is ahead only at distances below 8. From 9 on it is far slower than B: choose by the distance.
