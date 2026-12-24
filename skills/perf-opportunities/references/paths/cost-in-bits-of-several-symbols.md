# Cost in bits of several symbols

Problem: The cost in bits of a group of symbols: a sum of logarithms.

## Versions

- **A**: a library logarithm for each symbol
- **B** `astcenc-050`: the chances multiplied first, one library logarithm for the product
- **C** `ffmpeg-128`: a logarithm read from the bits of the float, for each symbol
- **D** `astcenc-050` + `ffmpeg-128`: product first, then one logarithm from the float bits
- **E**: a table by the first bits of the float, for each symbol
- **F** `brotli-051`: the logarithm of the total taken out of the sum, the others from a small table
- **G** `brotli-051` + `ffmpeg-069`: a table for all possible counts
- **H** `x264-036`: bit scan and a table for the next 7 bits
- **I** `libdeflate-049`: bit scan only

## Go straight to

- whole-number counts: **F** (`brotli-051`). Faster than A 3.8-4.7x, B 1.57-1.92x, C 1.93-2.6x, D 1.22-1.37x, G 1.04-1.15x, H 1.29-1.47x, I 1.48-1.85x.
- whole-number counts, build without AVX2: **G** (`brotli-051` + `ffmpeg-069`). Faster than A 3.6-5.3x, B 1.76-1.89x, C 2.2-2.7x, D 1.47-1.64x, F 1.0-1.28x, H 1.23-1.88x, I 1.06-1.56x.
- chances as floats, groups of 4 or more: **D** (`astcenc-050` + `ffmpeg-128`). Faster than A 3.6-8.3x, B 1.46-1.7x, C 1.46-3.7x, E 0.83-2.1x. Slower in some cases than E (most in "chances as floats, groups of 4", plain x86-64).
- exact result needed, chances as floats: **B** (`astcenc-050`). Faster than A 1.35-4.9x.

## Notes

- C, D, E and H are off by up to 0.05 bits for a group, F by up to 0.005 bits with large counts; B and G are exact. The bit scan alone (I) is off by whole bits and changes some choices.
- If the product itself is wanted, or it leaves the number range, see the path `product-of-many-factors`.
