# Byte flags packed to bits

Problem: Pack flags of one byte each into bits, the first flag into the highest bit; every value but 0 counts as true.

Search words: movemask, bitmask, packbits, bool

## Versions

- **A**: a branch for each flag sets a bit in the output
- **B**: each flag is compared with 0, shifted and joined with OR, no branch
- **C** `luajit-122`: 8 flags are read as one word, made 0 or 1, and gathered with one multiplication
- **D** `simdjson-067`: 8 flags are turned round, compared with 0, and the sign bits taken
- **E** `simdjson-067`: 16 flags at once, the bits are turned round in the mask
- **F** `simdjson-067`: 64 flags at once in two vectors, turned round by a shuffle before the compare. Needs AVX2.
- **G** `simdjson-067`: 64 flags at once with one instruction that tests bytes into a mask. Needs AVX-512.

## Go straight to

- size: up to about 30 flags: **D** (`simdjson-067`). Gain over A 2.1-19x, B 1.04-1.58x, C 1.07-1.14x, E 1.16-1.50x, F 1.12-1.58x, G 1.13-1.58x.
- size: hundreds of flags or more: **G** (`simdjson-067`). Gain over A 28-491x, B 6.9-16x, C 1.14-8.8x, D 2.6-6.0x, E 2.4-8.6x, F 0.91-1.32x.
  - On a processor without AVX-512: **F** (`simdjson-067`). Gain over A 24-352x, B 6.8-12x, C 3.8-6.7x, D 2.7-4.5x, E 3.8-6.5x.
    - On a processor without AVX2: **D** (`simdjson-067`). Gain over A 8.3-78x, B 2.3-2.7x, C 1.29-1.48x, E 1.38-1.49x.
- Anything else: **C** (`luajit-122`), the best over all measured cases without special needs. Gain over A 1.84-254x.

## Notes

- The flags of the last, unfinished byte stand in its high bits, the rest is 0.
- Shuffle and turned bits are needed only because the first flag goes into the highest bit.
