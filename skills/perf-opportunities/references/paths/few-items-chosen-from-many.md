# Few items chosen from many

Problem: Draw k different numbers below n in random order.

Search words: sampling, without replacement, fisher-yates

## Versions

- **A**: all n numbers are written down and shuffled; the first k are taken
- **B**: all n numbers are written down, but only the last k places are shuffled
- **C** `numpy-011`: for j from n-k to n-1 a number up to j is drawn; if it was taken before, j is taken instead; a hash set knows the taken ones; then the k numbers are shuffled
- **D** `numpy-011`: the same without the shuffle at the end. Not if the order must be random as well.
- **E** `numpy-011`: the same with the shuffle, but the list of the taken numbers itself is searched
- **F** `numpy-011` + `duckdb-001`: the same with the shuffle, but one bit for each of the n numbers says whether it is taken
- **G**: a number is drawn again until it is new; a hash set knows the taken ones
- **H**: only the end of the list of n numbers is shuffled, and only its changed places are kept, in a hash table

## Go straight to

- size: up to about 10 numbers drawn: **E** (`numpy-011`). Gain over A 10-32294x, B 1.17-124164x, C 1.26-1.52x, D 1.00-1.34x, F 0.97-4.1x, G 0.98-1.32x, H 1.43-1.73x.
- size: more than about 10 numbers drawn, and 2% or more of all: **B**. Gain over A 0.91-24x, C 1.24-4.8x, D 0.97-4.1x, E 2.6-2.7x, F 0.89-2.7x, G 0.92-6.5x, H 1.53-5.9x. Slower than F in "20000 of 1000000" (compiled for plain x86-64).
- size: many drawn, but far fewer than 1% (100,000 of 50 million):
  - Compiled for plain x86-64: **G**. Gain over A 701x, B 13x, C 1.11x, D 0.94x, F 2.2x, H 2.1x.
  - Compiled with AVX-512 allowed: **D** (`numpy-011`). Gain over A 738x, B 14x, C 1.27x, F 2.8x, G 1.11x, H 1.90x.
    - If the order must be random as well: **G**. Gain over A 667x, B 12x, C 1.15x, F 2.6x, H 1.72x.
- use: extra memory counts; size: 2% or more of the numbers drawn, more than about 100 (fewest bytes): **F** (`numpy-011` + `duckdb-001`). Gain over A 32x, B 32x, C 2.1-105x, D 2.1-105x, G 2.1-34x, H 4.2-210x.
- Anything else: **F** (`numpy-011` + `duckdb-001`), the best over all measured cases without special needs. Gain over A 0.37-32700x. Slower than A in "9000 of 10000" (compiled for plain x86-64).

## Notes

- See the path `several-items-of-a-hash-table` if the items lie in the buckets of a hash table and have no numbers.
- E looks through its list for each number: only for a few dozen.
- G gets slow if more than about half of the numbers are drawn.
- F clears only the words it has used, so its bits can be kept for the next draw.
- k must not be larger than n: G would never end.
- The extra memory is worked out from the sizes of the tables, not measured.
- Not exactly the same result: within the numbers that are drawn: each version uses the random numbers in another way, but every choice is equally likely.
