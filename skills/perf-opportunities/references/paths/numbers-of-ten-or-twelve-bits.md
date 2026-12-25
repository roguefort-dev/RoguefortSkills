# Numbers of ten or twelve bits

Problem: Unpack numbers of 4 to 12 bits that lie in memory without gaps.

Search words: bit unpacking, bit-packed, frame of reference

## Versions

- **A**: one routine for every width that collects the bits byte by byte
- **B**: one routine for every width that loads 8 bytes for each number, shifts and masks
- **C** `highway-063`: the same routine, compiled once for each width as a constant
- **D** `highway-063`: for each width a routine written by hand for a group of numbers that fills whole bytes, with fixed shifts
- **E** `highway-063` + `duckdb-070`: 32 numbers at a time from words of 32 bits, one instance for each width, with the 32 steps written out
- **F** `ffmpeg-175`: 8 numbers at a time: one shuffle brings the bytes of each number into its lane, then a multiplication and a shift. Not if the processor has no byte shuffle (SSSE3).

## Go straight to

- shape: one width of 4, 5, 10 or 12 bits: **F** (`ffmpeg-175`). Gain over A 8.9-32x, B 7.2-18x, C 3.8-9.8x, D 0.63-6.8x, E 1.05-5.5x. Slower than D in "unpack, 4 bits, 256 numbers" (compiled with AVX-512).
  - If the processor has no byte shuffle (SSSE3): **D** (`highway-063`). Gain over A 2.8-23x, B 1.48-20x, C 1.25-9.6x, E 0.80-3.2x. Slower than E in "unpack, 10 bits, 8 M numbers" (compiled for plain x86-64).
- shape: a width of 11 bits, so that a number can touch three bytes: **D** (`highway-063`). Gain over A 3.6-8.6x, B 1.79-4.2x, C 1.53-2.6x, E 0.95-1.10x.
- shape: blocks of 256 numbers with a width of their own: **D** (`highway-063`). Gain over A 3.7-12x, B 2.1-6.5x, C 1.66-4.1x, E 1.14-1.41x.
- Anything else: **D** (`highway-063`), the best over all measured cases without special needs. Gain over A 2.8-23x.

## Notes

- See the path `unpack-short-blocks-of-values` if values of up to 8 bits come in blocks of 16 bytes.
- See the path `numbers-packed-into-ten-or-twelve-bits` if the numbers are packed.
- See the path `packed-numbers-of-one-width` if the width can be anything from 1 to 31 bits.
- B, C and F read up to 16 bytes behind the numbers.
- F takes two bytes for each number, so it does not work for a width of 11 bits.
- D, E and F work on whole groups of numbers; the rest needs A, B or C.
