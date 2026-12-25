# Pieces of values with headers

Problem: Values are stored as one or more pieces in memory whose pieces can move; each piece has a header.

Search words: compact, varint, memory pool

## Versions

- **A**: each piece has its owner, its size and the next piece in its header, 24 bytes
- **B**: a value in one piece has only its owner in the header; the size is asked from the owner
- **C** `postgresql-069` + `zstd-118`: the size stands beside the owner in one word; a bit in it says that a link follows

## Go straight to

- use: the bytes for a value count (fewest bytes per value): **B**. Gain over A 1.14-2.0x, C 1.00x.
- use: values are read in random order; size: hundreds of thousands of values of 8 bytes: Take B or C: both read such a value with the same code, and the difference between them is chance.
  - Compiled for plain x86-64: **C** (`postgresql-069` + `zstd-118`). Gain over A 1.29x, B 1.12x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 1.29x, C 0.99x.
- use: values are built or moved, or read while they are few or longer than 8 bytes: **A**. Gain over B 0.82-1.42x, C 0.92-1.24x. Slower than B in "move 4000 values of one in ten over 12,800 bytes" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The size in C has 31 bits. Above about 2,000 bytes for a value the header does not matter.
- B and C take the same bytes. They differ when a piece is moved: C finds the size in the header, B must ask the owner.
