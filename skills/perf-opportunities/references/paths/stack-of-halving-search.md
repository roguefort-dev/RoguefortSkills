# Stack of halving search

Problem: Halve an interval again and again, drop the halves that fail a test, and give the smallest pieces that are left, in order.

Search words: iterative, recursion, bisect, bit stack, explicit stack

## Versions

- **A**: a function calls itself for both halves
- **B** `curl-019` + `esbuild-005`: a loop with a small array as its stack; only the right halves are pushed
- **C** `embree-006`: no stack: the place of the current piece is a whole number, and its lowest set bit says how far to go back up
- **D**: all pieces of one level are tested, and the ones that pass form the list for the next level

## Go straight to

- size: up to 10 levels; use: the test is one look into a table: **C** (`embree-006`). Gain over A 1.32-1.91x, B 1.06-1.43x, D 0.87-2.4x. Slower than D in "table, rough, 10 levels, 47 kept, ns per search" (compiled with AVX-512).
- size: 16 levels; use: the test is one look into a table: **D**. Gain over A 1.27-1.89x, B 1.10-1.51x, C 1.01-1.51x.
- use: the test takes some calculation, such as the bound of a curve: **C** (`embree-006`). Gain over A 1.31-2.2x, B 0.90-1.02x, D 0.85-1.18x. Slower than B in "curve, thin, 6 levels, 3 kept, ns per search" (compiled with AVX-512), D in "curve, thin, 16 levels, 3 kept, ns per search" (compiled for plain x86-64).
- Anything else: **C** (`embree-006`), the best over all measured cases without special needs. Gain over A 1.23-2.2x.

## Notes

- See the path `sum-over-a-tree-that-may-be-deep` if the depth has no small limit.
- See the path `large-read-with-bad-places` if the test is a read that fails on bad sectors.
- B has room for 32 levels in its array, C for 31 in a 32-bit number. Test the depth, or use a wider number.
- D needs two lists as long as the most pieces of a level. If the search can end at the first piece it finds, take B or C.
- C works because every step is an exact half. For uneven cuts take B.
