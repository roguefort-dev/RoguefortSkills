# Repeating pattern added to rows

Problem: Add a short pattern that repeats itself (dither) to rows of floats.

Search words: ring buffer, modulo, unaligned

## Versions

- **A**: the place in the pattern is wrapped around for each entry
- **B** `abseil-088`: the start of the pattern is stored again behind its end, so a block of 8 entries never wraps
- **C** `kfr-043`: the row is cut into runs that end where the pattern ends, with a plain loop for each run
- **D**: the wrapped places of 8 entries are computed in a vector, and a gather instruction loads them. Needs AVX2.

## Go straight to

- size: any: **B** (`abseil-088`). Gain over A 1.43-9.9x, C 1.08-1.71x, D 1.32-7.8x.

## Notes

- See the path `noise-added-to-rows` if the values must be random.
- The length of the pattern is a power of two here, and D needs that. For B it must also be at least one block.
- The timed loops of B and C were compiled for AVX2. They also run without it, with narrower vectors.
- B and D work on blocks of 8 entries. Treat the rest of a row as in A.
