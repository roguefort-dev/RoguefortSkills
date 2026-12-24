# Cost in bits of several symbols

Problem: The cost in bits of a group of symbols: a sum of logarithms.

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
  - Compiled for plain x86-64: **G** (`brotli-051` + `ffmpeg-069`). Gain over A 3.6-5.3x, B 1.76-1.89x, C 2.2-2.7x, D 1.47-1.64x, F 1.00-1.28x, H 1.23-1.88x.
  - Compiled with AVX-512 allowed: **F** (`brotli-051`). Gain over A 3.8-4.7x, B 1.57-1.92x, C 1.93-2.6x, D 1.22-1.37x, G 1.04-1.15x, H 1.29-1.47x.
    - If the result must be exact: **G** (`brotli-051` + `ffmpeg-069`). Gain over A 3.4-4.2x, B 1.51-1.71x.
- use: chances as floats: **D** (`astcenc-050` + `ffmpeg-128`). Gain over A 2.7-8.3x, B 1.46-2.5x, C 1.19-3.7x, E 0.83-2.1x. Slower than E in "chances as floats, groups of 4: ns per group" (compiled for plain x86-64).
  - If the result must be exact: **B** (`astcenc-050`). Gain over A 1.35-4.9x.
- Anything else: **B** (`astcenc-050`), the best over all measured cases without special needs.

## Notes

- See the path `product-of-many-factors` if the product itself is wanted, or it leaves the number range.
- A table by count is only possible for whole-number counts with a known limit.
- F is exact for small counts and nearly exact for large ones.
- A bit scan alone (`libdeflate-049`), without a table for the next bits, is off by whole bits and changes some choices.
- B and D hold only while the product stays in the number range: few symbols, no tiny chances.
- A chance of zero costs infinity with the library logarithm, but some finite number with C, D and the tables: test for it.
- Not exactly the same result: within 0.05 bits for a group of up to 8 symbols; the error grows with the group.
