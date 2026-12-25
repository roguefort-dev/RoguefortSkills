# Mask worked out instead of looked up

Problem: Get a small mask from a number: the bit of a place, or the colour of a square.

Search words: bitboard, chess

## Versions

- **A**: a table holds the bit for each place
- **B**: a table holds the colour for each square
- **C** `zlibng-053`: a shift or an exclusive or of the number gives the answer, without a table

## Go straight to

- size: the table is in the first cache; use: the bits of 8 places:
  - Compiled for plain x86-64: **A**. Gain over C 1.20x.
  - Compiled with AVX-512 allowed: **C** (`zlibng-053`). Gain over A 2.8x.
- size: the table is in the first cache; use: whether two squares have the same colour: **C** (`zlibng-053`). Gain over B 0.97-1.04x.
- size: the program has so much other data that the table is often not in the first caches: **C** (`zlibng-053`). Gain over A 2.7-5.9x, B 2.1-2.3x.
- Anything else: **C** (`zlibng-053`), the best over all measured cases without special needs. Gain over A 0.83-5.9x. Slower than A in "mask of 8 places" (compiled for plain x86-64).

## Notes

- For the colours both ways take the same time while the table is in the first cache.
