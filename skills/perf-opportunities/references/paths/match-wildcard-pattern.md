# Match wildcard pattern

Problem: Match many keys against a pattern with * and ?.

Search words: glob, backtracking, like

## Versions

- **A**: recursion at each character
- **B**: recursion only at a star, and a star at the end gives the answer at once
- **C** `abseil-010`: one loop that remembers the last star and goes back to it after a mismatch
- **D** `abseil-010`: the same; after a mismatch the key is searched for the character behind the star
- **E** `abseil-010`: the text before the first star or question mark is compared first, then the loop. Not if each pattern is used for a few keys only.
- **F**: the pattern is cut at its stars once; start and end are compared, the pieces between are searched in order. Not if each pattern is used for a few keys only.
- **G** `duckdb-044`: simple patterns become a compare of the start, the end, the whole or a search; the rest goes to the recursion. Not if each pattern is used for a few keys only.

## Go straight to

- shape: at most one fixed text with stars only at its ends: **F**. Gain over A 2.1-7.1x, B 0.93-7.6x, C 1.15-3.8x, D 0.96-3.1x, E 1.32-4.2x, G 0.76-1.43x. Slower than G in "*:profile on 1048576 keys" (compiled for plain x86-64).
  - If each pattern is used for a few keys only: **D** (`abseil-010`). Gain over A 0.86-2.4x, B 0.88-2.6x, C 0.83-1.31x. Slower than A in "user:1234:cart on 1048576 keys" (compiled with AVX-512), B in "user:* on 1048576 keys" (compiled with AVX-512), C in "user:1234:cart on 1048576 keys" (compiled for plain x86-64).
- shape: several fixed texts, or question marks: **D** (`abseil-010`). Gain over A 0.83-3.3x, B 0.91-3.5x, C 0.80-1.41x, E 1.04-1.51x, F 0.88-1.22x, G 1.14-3.2x. Slower than A in "item:????:* on 1048576 keys" (compiled with AVX-512), C in "item:????:* on 1048576 keys" (compiled with AVX-512), F in "item:????:* on 65536 keys" (compiled for plain x86-64).
- shape: hostile, many stars and a key that nearly matches: **F**. Gain over A 777-809x, B 794-906x, C 6.9-7.3x, D 6.5-6.7x, E 7.9-8.7x, G 774-805x.
  - If each pattern is used for a few keys only: **D** (`abseil-010`). Gain over A 120x, B 122-134x, C 1.07-1.08x.
- Anything else: **D** (`abseil-010`), the best over all measured cases without special needs. Gain over A 0.83-120x. Slower than A in "item:????:* on 1048576 keys" (compiled with AVX-512).

## Notes

- The recursion in A, B and G takes exponential time for hostile patterns: do not use it for patterns from outside.
- Here ? stands for one byte. In UTF-8 a character can have several.
