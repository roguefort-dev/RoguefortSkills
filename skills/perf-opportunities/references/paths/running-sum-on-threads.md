# Running sum on threads

Problem: For each place of a list of 32-bit whole numbers, the sum of all numbers before it, such as the start places of parts from their sizes.

Search words: exclusive scan, cumulative, offsets

## Versions

- **A**: one loop on one thread
- **B** `bevy-147`: a running sum inside each of many small blocks (256 to 16,384 numbers) that the threads take from a counter, then one over the totals of the blocks, then the total before each block is added to its elements. Needs several free threads.
- **C** `bevy-147`: the same with one large block for each thread. Needs several free threads.
- **D**: a first pass only adds up one block for each thread and writes nothing; the second pass writes the running sums from the known starts. Needs several free threads.
- **E** `onetbb-001`: the same with one block more than threads: the first block is written at once in the first pass, since its start is known. Needs several free threads.

## Go straight to

- size: about 4,000 numbers:
  - Compiled for plain x86-64: **E** (`onetbb-001`). Gain over A 1.23x, B 1.96x, C 1.48x, D 1.05x.
    - On one thread: **A**.
  - Compiled with AVX-512 allowed: **A**. Gain over B 3.5x, C 3.6x, D 1.46x, E 1.60x.
- size: 65,000 numbers to a million: **D**. Gain over A 1.83-2.3x, B 1.08-2.1x, C 0.99-1.12x, E 1.05-1.19x.
  - On one thread: **A**.
- size: many millions of numbers, more than the caches hold: **E** (`onetbb-001`). Gain over A 1.13-1.21x, B 1.41-1.48x, C 1.38-1.48x, D 1.02-1.15x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `prefix-sums-in-single-precision` if the numbers are floats.
- Measured with 4 threads that already wait in a loop. If threads have to be started or woken first, one thread wins for longer lists too.
- With floats, B to E add in another order: the result is then the same only within rounding.
