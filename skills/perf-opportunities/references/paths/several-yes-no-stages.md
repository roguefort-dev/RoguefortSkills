# Several yes no stages

Problem: Ask for each of a group of queries whether any of several lists holds a hit for it.

Search words: shadow ray, any hit, bvh

## Versions

- **A**: each query goes through every list
- **B** `memcached-107`: a flag for each query says that it has its answer; each list tests the flags
- **C** `embree-046`: a mask holds the queries that are still open; each list visits only those, and all ends when the mask is empty. Not if a group can have more than 64 queries (or use one mask for each 64).
- **D** `ripgrep-011`: one query goes through the lists until the first hit, then the next query starts

## Go straight to

- rate: about 5% of the queries end with yes; size: 4 lists of 4 items: **A**. Gain over B 1.11-1.34x, C 1.17-1.34x, D 1.05-1.08x.
- rate: about 5% of the queries end with yes; size: 16 lists of 32 to 2,000 items: **A**. Gain over B 0.96-1.03x, C 0.96-1.11x, D 0.96-1.09x.
- rate: 40% to 75% of the queries end with yes; size: 4 lists of 4 items: **C** (`embree-046`). Gain over A 1.43-6.2x, B 1.49-4.1x, D 1.13-2.5x.
  - If a group can have more than 64 queries (or use one mask for each 64): **D** (`ripgrep-011`). Gain over A 1.21-2.4x, B 1.32-1.61x.
- rate: half or more of the queries end with yes; size: 16 lists of 32 to 2,000 items: **D** (`ripgrep-011`). Gain over A 1.19-2.8x, B 0.91-1.44x, C 0.87-1.06x. Slower than C in "16 lists of 32, 64 queries, 89% yes, ns per query" (compiled with AVX-512).
- Anything else: **D** (`ripgrep-011`), the best over all measured cases without special needs. Gain over A 0.92-2.8x.

## Notes

- See the path `queries-through-many-stages` if each stage is a test on the query itself, not a search in a list.
- Only for questions with yes or no: no later list may be able to change an answer.
- No version leaves a list at its first hit. That is a further step, and it was not timed.
