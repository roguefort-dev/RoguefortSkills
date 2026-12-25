# Occurrences of a character in 16 bit text

Problem: Count how often one character stands in a text of 16-bit units.

Search words: popcount, utf-16, reduction

## Versions

- **A**: a loop with a branch for each hit, which the compiler does not turn into vectors
- **B**: a plain counting loop, left to the compiler
- **C**: eight units at a time become a mask whose bits are counted; the rest one by one
- **D** `memchr-026`: the same; a rest of more than half a block is counted with a last block that overlaps, whose units that were counted before are shifted out
- **E** `memchr-026`: the same for every rest
- **F** `memchr-026` + `simdutf-055`: sixteen units are packed into bytes before the compare; overlapping last block. Not if the character can be 0 or above 254.
- **G** `simdutf-038`: the result of the compare is subtracted from counters in the lanes, which are added up now and then; the rest one by one

## Go straight to

- size: up to about 40 units: **F** (`memchr-026` + `simdutf-055`). Gain over A 1.98-5.8x, B 1.37-2.3x, C 1.66-2.4x, D 1.40-2.2x, E 1.17-1.59x, G 1.02-2.5x.
  - If the character can be 0 or above 254: **E** (`memchr-026`). Gain over A 1.70-4.0x, B 0.87-1.88x, C 1.05-1.93x, D 0.97-1.82x, G 0.64-2.1x. Slower than B in "31 units, hit every 3" (compiled for plain x86-64), G in "31 units, hit every 3" (compiled for plain x86-64).
- size: a thousand units or more: **G** (`simdutf-038`). Gain over A 7.5-17x, B 1.32-2.9x, C 1.63-2.8x, D 1.63-2.9x, E 1.61-2.8x, F 0.85-1.48x. Slower than F in "1,000,000 units, hit every 3" (compiled with AVX-512).
- Anything else: **G** (`simdutf-038`), the best over all measured cases without special needs. Gain over A 1.13-17x.

## Notes

- The counters of G have 16 bits: empty them before 65,536 blocks have been added.
- Texts shorter than one block need the plain loop in D, E and F.
- A was kept from vectors on purpose, by a barrier in the loop that costs a little itself; B is what the same loop becomes when the compiler is free.
