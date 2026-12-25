# Blocks with an equal part

Problem: Look among the last blocks of 16 bytes for one that agrees with a given block in its upper n bits and in its mode bits.

Search words: movemask

## Versions

- **A**: the fields are decoded and compared bit by bit
- **B**: the fields are compared byte by byte, the last part with a shift
- **C** `astcenc-098`: both blocks are joined with XOR and a mask for the upper n bits; the mode bits are compared apart
- **D** `astcenc-098`: one mask holds the upper n bits and the mode bits, so one test is left
- **E** `astcenc-098`: the same mask, but the upper 64 bits are compared first and the lower ones only if they fit
- **F** `astcenc-098` + `simdjson-067`: four blocks at a time are compared under the mask, the result is a bit for each. Needs AVX2.

## Go straight to

- size: any: **E** (`astcenc-098`). Gain over A 4.4-13x, B 2.8-6.3x, C 2.1-6.3x, D 0.89-2.1x, F 0.94-1.35x. Slower than D in "no match, last 4 blocks: ns per search" (compiled with AVX-512).

## Notes

- See the path `two-blocks-combined-at-a-bit` if two blocks shall be joined, not compared.
- n must lie between 1 and 128: a shift by the full width of the word is not defined.
