# Matches from chains in order

Problem: For each key of a batch, list all rows of its chain; the output stays in the order of the keys.

Search words: hash join, probe, interleave

## Versions

- **A**: one chain after the other
- **B** `folly-058`: 8 chains are walked in turns, and the next row of each is prefetched; each has a buffer, and the buffers are joined in order
- **C** `folly-058`: 16 chains are walked in turns, in the same way
- **D** `redis-135`: 16 chains in turns with prefetch; a finished one is replaced by the next key at once, and a counting pass restores the order at the end
- **E** `meshopt-078`: the rows of a key lie side by side, found through a list of starts. Needs a storage order of its own.

## Go straight to

- size: all rows fit the caches: **E** (`meshopt-078`). Gain over A 0.85-3.2x, B 1.72-5.2x, C 2.5-6.7x, D 1.56-3.2x. Slower than A in "2,000 nodes, 1 rows for a key (each): ns per match" (compiled for plain x86-64).
  - If the storage order is given: **A**. Gain over B 1.49-2.4x, C 1.95-3.1x, D 0.90-2.1x.
- size: millions of rows; shape: a few rows for each key: **D** (`redis-135`). Gain over A 1.28-6.8x, B 1.96-5.7x, C 1.22-4.5x, E 1.14-3.3x.
- size: millions of rows; shape: about 30 rows for each key: **E** (`meshopt-078`). Gain over A 16-17x, B 8.9-9.6x, C 7.1-7.6x, D 1.75-1.81x.
  - If the storage order is given: **D** (`redis-135`). Gain over A 9.2-9.5x, B 5.1-5.3x, C 4.1-4.2x.
- Anything else: **D** (`redis-135`), the best over all measured cases without special needs. Gain over A 0.48-9.5x. Slower than A in "2,000 nodes, 4 rows for a key (each): ns per match" (compiled for plain x86-64).

## Notes

- Rows side by side need all rows before the first question. The time to arrange them is not measured here.
