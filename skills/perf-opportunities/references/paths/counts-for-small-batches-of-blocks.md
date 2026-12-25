# Counts for small batches of blocks

Problem: Count in a large table with a counter for each block, for one small batch after the other; each batch must start from zero.

Search words: generation, memset

## Versions

- **A**: the whole table is cleared after each batch
- **B**: the range between the lowest and the highest place of the batch is cleared
- **C** `duckstation-216`: the table is cleared from its start up to the highest place of the batch
- **D** `meshopt-009`: the batch is walked a second time and its places are set to zero
- **E** `eigen-020`: places that were zero go on a list; the places on the list are cleared
- **F** `sqlite-052`: the upper half of a counter holds the number of the batch; an old number counts as zero

## Go straight to

- size: the table has many more counters than the batch has entries: **D** (`meshopt-009`). Gain over A 1.57-1387x, B 0.84-924x, C 2.0-1024x, E 0.89-3.1x, F 0.57-3.3x. Slower than B in "500000 counters, 100 in a batch, close together" (compiled with AVX-512), E in "500000 counters, 6 in a batch, anywhere" (compiled for plain x86-64), F in "500000 counters, 100 in a batch, close, one far away" (compiled with AVX-512).
- size: the table has only about three times as many counters as the batch has entries: **A**. Gain over B 1.02-1.28x, C 1.01-1.16x, D 1.12-1.24x, E 2.3-3.2x, F 0.98-1.22x.
- Anything else: **D** (`meshopt-009`), the best over all measured cases without special needs. Gain over A 0.81-1387x. Slower than A in "300 counters, 100 in a batch, close together" (compiled for plain x86-64).

## Notes

- See the path `counts-of-small-keys-in-short-calls` if the keys can be any number of 16 bits and the number of different ones is asked.
- F: clear the table when the number of the batch wraps around, and keep a batch below 65,536 equal entries.
- E also gives the reader each block of the batch once.
- The table belongs to one thread.
- An empty batch has no lowest and highest place: B must skip it.
