# Rows picked from many batches

Problem: Build a column from a list of (batch, row) pairs, where each batch knows how its values are stored.

Search words: interleave, concatenate, take

## Versions

- **A**: a virtual call on the batch for each row
- **B** `duckdb-108`: neighbouring pairs of the same batch are found first; one call looks up the whole stretch
- **C** `duckdb-021` + `duckdb-108`: the pairs are sorted by batch with a counting sort; one call for each batch writes its values to their places
- **D** `datafusion-090`: neighbouring rows are joined to ranges (first row, length); one call for each stretch copies its ranges

## Go straight to

- order: many neighbouring pairs name the same batch, or there is only one batch: **B** (`duckdb-108`). Gain over A 1.58-3.0x, C 1.99-3.0x, D 0.87-5.3x. Slower than D in "1 batches from memory, ranges of 50 neighbouring rows: ns per row" (compiled for plain x86-64).
- order: neighbouring pairs name different batches: **C** (`duckdb-021` + `duckdb-108`). Gain over A 2.1-2.6x, B 2.7-3.3x, D 3.5-4.3x.
- Anything else: **B** (`duckdb-108`), the best over all measured cases without special needs. Gain over A 0.77-3.0x. Slower than A in "100 batches from memory, batches and rows at random: ns per row" (compiled for plain x86-64).

## Notes

- See the path `rows-split-over-many-targets` for the opposite way, one batch taken apart by target.
- In B and C the one call for many rows tests the largest row number once, before it reads: a wrong row number is found before anything of that call is written. D tests each range before it copies it, A each row.
