# Quoted length of a text column

Problem: The total length of all texts of a column, lying in one block of bytes, when each text is quoted and each quote in it doubled.

Search words: csv, escape, popcount

## Versions

- **A**: quotes counted in each text
- **B** `duckdb-110`: the whole block asked first for a quote
- **C** `polars-077`: one running count over the block

## Go straight to

- hits: no quote in the whole block: **B** (`duckdb-110`). Gain over A 3.9-166x, C 1.78-2.8x.
- hits: at least one quote: **C** (`polars-077`). Gain over A 1.97-87x, B 1.96-88x.
- Anything else: **C** (`polars-077`), the best over all measured cases without special needs. Gain over A 1.97-87x.

## Notes

- See the path `text-column-in-one-piece` if the letters are changed.
- See the path `utf-8-test-of-a-text-column` if the bytes are tested.
- See the path `quote-a-name` if the quoted text itself is needed.
- Only the sum over the column was measured, not a length for each text.
- B and C take the length of the whole block: right only if the texts fill it without gaps or overlaps. A slice of a column must be cut to its own bytes first.
