# Owner of each item in a batch

Problem: Each item of a batch names its owner by a number; add a value of the owner to each item.

Search words: join, dictionary, run, broadcast

## Versions

- **A**: the owner is looked up for each item
- **B** `duckdb-112`: all numbers of the batch are compared with the first one; if they are equal, one lookup serves the whole batch, else A
- **C** `haproxy-080`: the last number and its answer are kept; a lookup is made only if the number changes
- **D** `h2o-027`: the end of each run of equal numbers is searched, and one lookup serves the run

## Go straight to

- order: most batches have a single owner: **B** (`duckdb-112`). Gain over A 1.13-5.5x, C 1.20-4.7x, D 1.08-2.3x.
- order: short runs of the same owner, or no runs; use: the owner is found by its index, or the table fits in the near caches: **A**. Gain over B 0.95-1.50x, C 1.02-2.6x, D 1.17-2.9x.
- order: short runs of the same owner; use: a hash table that does not fit in the caches: **C** (`haproxy-080`). Gain over A 1.14-1.22x, B 1.13-1.19x, D 1.04-1.13x.
- order: no runs; use: a hash table that does not fit in the caches: **A**. Gain over B 0.98-1.05x, C 1.05-1.12x, D 1.53-1.65x.
- Anything else: **B** (`duckdb-112`), the best over all measured cases without special needs. Gain over A 0.67-5.5x. Slower than A in "by index, 1000 owners, batches of 8, runs of about 6" (compiled with AVX-512).

## Notes

- See the path `small-items-of-a-flow-before-a-costly-stage` if items of one owner can be joined before a costly stage.
- B, C and D are right only if the owner does not change while the batch runs.
- B and C look at the first item, so leave empty batches out before.
