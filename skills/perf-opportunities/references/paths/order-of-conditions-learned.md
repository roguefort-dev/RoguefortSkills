# Order of conditions learned

Problem: Filter batches of rows by several conditions that must all hold, some of them slow.

Search words: predicate ordering, selectivity, short circuit, conjunction

## Versions

- **A**: the conditions run in the order in which they were written, slow ones first
- **B** `duckdb-045`: the cheap ones first, by assumed costs. Not if a condition can fail or has an effect, or guards the one behind it.
- **C** `sqlite-032`: the one that drops most rows of the first batch goes first. Not if a condition can fail or has an effect, or guards the one behind it.
- **D** `sqlite-032`: sorted by assumed cost divided by the share of rows dropped, which is known from a sample. Not if a condition can fail or has an effect, or guards the one behind it. Not if no sample of the whole table can be taken before the filter starts.
- **E** `sqlite-032`: time and dropped rows of each condition are measured in every batch, and the conditions are sorted by their quotient. Not if a condition can fail or has an effect, or guards the one behind it.
- **F** `sqlite-032`: the same, and old figures are halved from time to time. Not if a condition can fail or has an effect, or guards the one behind it.
- **G** `duckdb-153`: two neighbours change places now and then, and stay so if the whole filter became faster. Not if a condition can fail or has an effect, or guards the one behind it.

## Go straight to

- shape: the data stay alike from the first batch to the last: **F** (`sqlite-032`). Gain over A 0.99-14x, B 0.96-1.38x, C 0.93-3.7x, D 0.91-1.00x, E 0.99-1.01x, G 0.99-4.0x.
  - If a condition can fail or has an effect, or guards the one behind it: **A**.
- shape: the data change on the way, so that another condition drops most: **F** (`sqlite-032`). Gain over A 4.4x, B 1.08-1.10x, C 2.3x, D 0.99-1.00x, E 1.02-1.03x, G 2.4-2.5x.
  - If a condition can fail or has an effect, or guards the one behind it: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `ids-that-match-several-filters` if an index gives the matching rows of each condition.
- See the path `rows-that-match-any-condition` if one condition that holds is enough.
- See the path `filter-several-conditions` if it is known before which condition drops most, and all of them are cheap.
- See the path `inputs-that-mostly-fail-a-test` if the cost of each condition is known and nearly all inputs fail.
- The sample for D must come from the whole table; one from the first batches is wrong if the data change.
- Read the clock once for each condition and batch, not for each row.
