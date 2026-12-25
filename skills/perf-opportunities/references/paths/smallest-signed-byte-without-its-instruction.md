# Smallest signed byte without its instruction

Problem: Find the smallest of many signed bytes; plain x86-64 has no instruction for the minimum of signed bytes.

Search words: xor, sign flip, sse2, sse4

## Versions

- **A**: a plain loop, left to the compiler
- **B** `duckstation-192`: the missing instruction is made from three others: compare, AND, AND NOT
- **C**: the instruction itself, in a function for newer processors. Not on a processor without SSE4.1.

## Go straight to

- size: any: **C**. Gain over A 2.1-27x, B 0.89-5.5x. Slower than B in "least of 16 signed bytes" (compiled for plain x86-64).
  - On a processor without SSE4.1: **B** (`duckstation-192`). Gain over A 2.4-18x.

## Notes

- See the path `one-algorithm-on-several-lane-types` if one search is to be written once for several widths.
- See the path `first-place-of-a-byte-without-a-mask-instruction` if the mask of the lanes is the missing instruction.
- A compiler that may use SSE4.1 can turn B into the instruction by itself.
- B and C take whole blocks of 16 bytes. For the rest use a last block that overlaps, which does not change a minimum.
