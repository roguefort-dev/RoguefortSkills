# One pass of a byte sort

Problem: One stable pass of a radix sort: count the values of one byte of each key, then move all keys to their places.

Search words: counting sort, scatter, write combining

## Versions

- **A**: one table of counters; one key after the other
- **B**: one table, and each update is an atomic addition
- **C** `zstd-119`: neighbouring keys count into four tables, which are added up; the move as in A
- **D** `ispc-001`: the input is cut into eight parts, each with a table of its own; count and move take one key of each part in turn; the tables follow each other without a gap
- **E** `ispc-001`: the same, with gathers for keys and counters. Needs AVX2.
- **F** `ispc-001`: as D, but the tables lie one cache line further apart
- **G** `ispc-001`: four threads, each with its own part of the keys and its own table. Needs several free threads.
- **H** `ispc-001`: the same with eight threads. Needs several free threads.

## Go straight to

- size: a few thousand keys; shape: the values of the byte are spread evenly: **A**. Gain over B 5.4-5.8x, C 1.00-1.01x, D 1.76-6.3x, E 4.2-9.3x, F 1.13-1.19x.
- size: a few thousand keys; shape: one value is frequent, or equal values stand together: **F** (`ispc-001`). Gain over A 1.27-2.1x, B 3.2-4.8x, C 1.01-1.52x, D 1.47-5.5x, E 2.9-8.0x.
- size: a million keys or more: **H** (`ispc-001`). Gain over A 3.0-6.7x, B 9.5-16x, C 2.8-5.2x, D 2.8-8.5x, E 8.1-16x, F 2.8-8.6x, G 0.94-1.61x.
  - On one thread: **C** (`zstd-119`). Gain over A 1.01-1.38x, B 3.1-5.5x, D 0.82-2.7x, E 2.5-4.9x, F 0.82-2.7x. Slower than D in "count and move 1048576 keys, byte half share one value: ns per key" (compiled with AVX-512), F in "count and move 1048576 keys, byte half share one value: ns per key" (compiled with AVX-512).
- Anything else: **C** (`zstd-119`), the best over all measured cases without special needs. Gain over A 0.99-1.38x.

## Notes

- See the path `values-of-one-byte-counted` if only the counts are needed.
- See the path `radix-sort-row-numbers` for the whole sort of row numbers by a key.
- See the path `move-ids-to-buckets-by-a-far-key` if only ids are moved, and the key lies in other memory.
- The parts must stand in the order of the input in the sums over all tables, or the sort is not stable.
- D is slow for short inputs because its tables of exactly 1 KB make loads and stores meet at equal places of a page.
- The threads were running and waiting for work. Starting them for each pass costs far more than a pass over a few thousand keys.
- C to F were measured with lengths that eight divides. Count and move the last keys of other lengths apart; in D to F they belong to the last of the eight parts, or the sort is not stable.
