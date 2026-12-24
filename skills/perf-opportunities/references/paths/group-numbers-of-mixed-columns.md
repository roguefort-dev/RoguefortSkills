# Group numbers of mixed columns

Problem: Give each row the number of its group, where the key is made of two number columns and one of texts.

## Versions

- **A**: every row is written into one key of bytes, cell by cell, and looked up
- **B** `duckdb-005`: every row is written into a key of bytes, one column after the other for a batch
- **C** `arrow-044`: hash and comparison work on the columns; a row is written as bytes only if its key is new
- **D** `arrow-044` + `duckdb-108` + `duckdb-007`: the same, the hashes are made column by column for a batch, and a slot holds some bits of the hash
- **E** `duckdb-009`: a batch is looked up at once: candidates for all rows, comparison column by column, and the rows without a match go round again
- **F** `polars-022`: a key of fixed size with both numbers and a wide hash of the text. Goes wrong for some inputs.

## Go straight to

- hits: at most one row in ten starts a new group: **F** (`polars-022`). Gain over A 1.46-2.1x, B 1.44-2.2x, C 1.41-2.1x, D 1.38-2.1x, E 1.66-2.6x.
  - If the input is not known to be harmless: **A**. Gain over B 0.94-1.16x, C 0.92-1.06x, D 0.90-1.06x, E 1.07-1.35x.
- hits: most rows start a new group: **F** (`polars-022`). Gain over A 1.56-2.1x, B 1.30-1.63x, C 1.19-1.44x, D 1.20-1.46x, E 1.35-1.61x.
  - If the input is not known to be harmless: **C** (`arrow-044`). Gain over A 1.29-1.45x, B 1.08-1.13x, D 1.00-1.03x, E 1.11-1.14x.
- Anything else: **C** (`arrow-044`), the best over all measured cases without special needs.

## Notes

- See the path `groups-by-two-small-keys` if all key columns are numbers.
- See the path `composite-group-key` if all rows are in memory and stay there.
- Not exactly the same result: within the trust in a hash: F takes two texts with the same 128-bit hash for one, all others compare the texts; E may number the new groups of a batch in another order.
