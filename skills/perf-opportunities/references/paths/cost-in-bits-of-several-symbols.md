# Cost in bits of several symbols

Problem: The cost in bits of a group of symbols: a sum of logarithms.

Search words: entropy, log2, rate-distortion

## Versions

- **A**: a library logarithm for each symbol
- **B** `astcenc-050`: the chances multiplied first, one library logarithm for the product
- **C** `ffmpeg-128`: a logarithm read from the bits of the float, for each symbol. Not exact.
- **D** `astcenc-050` + `ffmpeg-128`: product first, then one logarithm from the float bits. Not exact.
- **E**: a table by the first bits of the float, for each symbol. Not exact.
- **F** `brotli-051`: the logarithm of the total worked out once; those of small counts read from a table, of large counts from the float bits. Not exact.
- **G** `brotli-051` + `ffmpeg-069`: the logarithm of the total worked out once; those of all possible counts read from a table
- **H** `x264-036`: bit scan and a table for the next 7 bits. Not exact.

## Go straight to

- use: whole-number counts:
  - Compiled for plain x86-64: **G** (`brotli-051` + `ffmpeg-069`). Gain over A 3.6-5.0x, B 1.77-1.97x, C 2.2-3.0x, D 1.46-1.74x, F 1.02-1.29x, H 1.24-1.59x.
  - Compiled with AVX-512 allowed: **F** (`brotli-051`). Gain over A 3.8-4.6x, B 1.62-1.86x, C 1.92-2.6x, D 1.25-1.38x, G 1.08-1.22x, H 1.27-1.63x.
    - If the result must be exact: **G** (`brotli-051` + `ffmpeg-069`). Gain over A 3.2-4.1x, B 1.49-1.65x.
- use: chances as floats: **D** (`astcenc-050` + `ffmpeg-128`). Gain over A 2.5-7.4x, B 1.46-1.82x, C 1.18-3.3x, E 0.86-1.95x. Slower than E in "chances as floats, groups of 4: ns per group" (compiled for plain x86-64).
  - If the result must be exact: **B** (`astcenc-050`). Gain over A 1.35-4.3x.
- Anything else: **B** (`astcenc-050`), the best over all measured cases without special needs. Gain over A 1.35-4.3x.

## Notes

- See the path `product-of-many-factors` if the product itself is wanted, or it leaves the number range.
- See the path `logarithm-from-a-small-table` if the logarithm of any number is wanted, not the cost of a chance.
- A table by count is only possible for whole-number counts with a known limit.
- F is exact for small counts and nearly exact for large ones.
- A bit scan alone (`libdeflate-049`), without a table for the next bits, is off by whole bits and changes some choices.
- B and D hold only while the product stays in the number range: few symbols, no tiny chances.
- A chance of zero costs infinity with the library logarithm, but some finite number with C, D and the tables: test for it.
- Not exactly the same result: within 0.05 bits for a group of up to 8 symbols; the error grows with the group.
