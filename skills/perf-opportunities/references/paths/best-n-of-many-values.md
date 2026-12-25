# Best n of many values

Problem: Find the n smallest (or largest) of many numbers with their places, sorted.

Search words: top-k, partial sort, quickselect, argsort

## Versions

- **A**: all pairs of value and place are sorted
- **B** `redis-012`: a selection puts the n best in front, only those are sorted
- **C** `speexdsp-020`: a sorted list of the n best; the worst one is removed, the place is searched from the end, the new one is inserted
- **D** `speexdsp-020`: the same list, with the comparison and the shift in one loop from the worst end
- **E**: a heap of the n best: the worst is taken out, then the new one is put in
- **F**: a heap in which the new one replaces the worst in one step
- **G** `tantivy-010`: values that beat the limit go into a buffer of 2n, which is cut to n by a selection when full
- **H** `tantivy-010`: a buffer of 2n, at least 1,024, that is sorted when full; value and place in one whole number
- **I** `faiss-059`: 16 values at once are compared with the worst kept one; only the hits go into the heap. Needs AVX2.
- **J** `faiss-059` + `tantivy-010`: the same, but the hits go into a buffer of 2n. Needs AVX2.
- **K** `faiss-004`: 32 lanes keep one best value each, then the n best of these are taken. Not exact. Needs AVX2.
- **L** `faiss-004`: 32 lanes keep three values each. Not exact. Needs AVX2.

## Go straight to

- order: random, or most values come after better ones; use: n up to about 100, and at most about 2% of the values: **I** (`faiss-059`). Gain over A 2.2-771x, B 1.74-103x, C 1.03-14x, D 0.79-11x, E 1.34-14x, F 1.21-16x, G 1.03-8.5x, H 1.07-33x, J 0.82-2.1x, K 0.64-1.40x, L 1.68-7.5x. Slower than D in "n = 100 of 4096 values, rising" (compiled with AVX-512), J in "n = 1 of 65536 values, rising" (compiled with AVX-512), K in "n = 10 of 4096 values, random" (compiled for plain x86-64).
  - On a processor without AVX2: **G** (`tantivy-010`). Gain over A 1.66-95x, B 1.71-12x, C 0.77-2.1x, D 0.59-2.4x, E 1.14-1.69x, F 1.18-1.84x, H 0.90-5.6x. Slower than C in "n = 100 of 4096 values, rising" (compiled for plain x86-64), D in "n = 100 of 4096 values, rising" (compiled for plain x86-64).
- order: random, or most values come after better ones; use: n of about 1,000, and at most about 2% of the values: **J** (`faiss-059` + `tantivy-010`). Gain over A 3.1-173x, B 2.4-51x, C 1.44-22x, D 1.07-25x, E 2.6-7.6x, F 2.7-8.2x, G 1.42-4.4x, H 0.96-4.4x, I 0.93-5.1x.
  - On a processor without AVX2: **G** (`tantivy-010`). Gain over A 1.89-60x, B 1.70-12x, C 0.88-15x, D 0.65-17x, E 1.60-4.0x, F 1.66-3.9x, H 0.58-1.75x. Slower than C in "n = 1000 of 65536 values, rising" (compiled for plain x86-64), D in "n = 1000 of 65536 values, rising" (compiled for plain x86-64), H in "n = 1000 of 65536 values, rising" (compiled for plain x86-64).
- order: random; use: n of about a quarter of the values: **B** (`redis-012`). Gain over A 2.8x, C 21-22x, D 24-25x, E 3.4-3.7x, F 3.6-3.9x, G 1.23-1.25x, H 1.62-1.63x, I 3.0-3.3x, J 1.21-1.22x.
- order: most values come after better ones; use: n of about a quarter of the values: **D** (`speexdsp-020`). Gain over A 1.89-2.0x, B 9.2-9.9x, C 1.36-1.42x, E 12x, F 12x, G 8.0-8.4x, H 1.42-1.78x, I 11-12x, J 7.8-8.4x.
- order: nearly every value beats all before it; use: only the best one (n = 1): **K** (`faiss-004`). Gain over A 16-766x, B 22-83x, C 20-54x, D 11-35x, E 7.3-27x, F 20-55x, G 92-222x, H 16-196x, I 9.4-41x, J 97-234x, L 2.4-7.2x.
  - If the result must be exact: **E**. Gain over A 2.2-28x, B 2.5-3.4x, C 1.96-2.8x, D 1.22-1.56x, F 2.0-2.8x, G 8.1-13x, H 2.1-8.6x, I 1.07-1.91x, J 8.5-14x.
- order: nearly every value beats all before it; use: n of about 10: **K** (`faiss-004`). Gain over A 11-759x, B 15-83x, C 57-198x, D 47-174x, E 42-171x, F 36-179x, G 63-237x, H 43-195x, I 33-270x, J 64-244x, L 1.95-7.1x.
  - If the result must be exact: **B** (`redis-012`). Gain over A 0.69-11x, C 2.3-3.7x, D 2.1-3.1x, E 1.99-2.8x, F 2.1-2.6x, G 2.6-4.4x, H 2.3-3.6x, I 1.78-3.7x, J 2.6-4.6x. Slower than A in "n = 10 of 4096 values, falling" (compiled for plain x86-64).
- order: nearly every value beats all before it; use: n of 100 or more: **B** (`redis-012`). Gain over A 0.27-11x, C 15-215x, D 18-261x, E 3.8-12x, F 3.6-11x, G 1.49-3.2x, H 1.66-6.2x, I 3.8-12x, J 1.51-3.3x. Slower than A in "n = 1000 of 4096 values, falling" (compiled for plain x86-64).
- Anything else: **G** (`tantivy-010`), the best over all measured cases without special needs. Gain over A 0.17-95x. Slower than A in "n = 10 of 4096 values, falling" (compiled for plain x86-64).

## Notes

- See the path `best-hits-by-score-and-number` if each value comes with a number of its own, and equal values are ordered by it.
- See the path `best-n-of-small-whole-numbers` if the values are small whole numbers.
- See the path `page-out-of-a-sorted-list` if the page begins in the middle or at the end of the sorted list.
- See the path `items-taken-smallest-first-after-filling` if more items may be asked for later.
- Leave out "not a number" first: A and B sort it before or behind all others, by its sign; C and D go wrong if one is among the first n; the rest drop it.
- E to L drop infinity as well: with fewer than n finite values, places are missing or a filler stands there.
- 0 and -0: A and B put -0 first, the others take them as equal.
- H as measured is right only for values from 0 up, because it orders them by their bits.
- The versions with 16 values at once read whole blocks: treat the rest of the input apart.
- K and L can lose a value when several of the best fall into the same lane. K gives at most 32 values, L at most 96.
- Not exactly the same result: within what K and L miss: some of the n best can be absent there; all others give the same.
