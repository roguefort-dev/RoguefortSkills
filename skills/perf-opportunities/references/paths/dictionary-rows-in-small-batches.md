# Dictionary rows in small batches

Problem: Work out something for each row (a hash, a length) of a dictionary column that comes in small batches.

## Versions

- **A**: the work is done for each row
- **B** `duckdb-067`: once for each word of the dictionary, for every batch again
- **C** `duckdb-067` + `duckdb-093`: the results are kept while the dictionary stays the same
- **D** `duckdb-093`: kept, each word worked out when a row first needs it
- **E** `duckdb-093`: kept, row by row if the dictionary is longer than the batch
- **F** `datafusion-093`: words not in use dropped, then once for each word

## Go straight to

- size: up to a few thousand words; use: the same dictionary for many batches: **E** (`duckdb-093`). Gain over A 16-23x, B 1.14-17x, C 0.98-1.03x, D 2.1-2.5x, F 1.15-18x.
- size: far more words than rows in a batch; use: the same dictionary, all its words in use over time: **C** (`duckdb-067` + `duckdb-093`). Gain over A 13-15x, B 950-1347x, D 2.9-4.7x, E 13-15x, F 24-36x.
- size: far more words than rows in a batch; use: the same dictionary, only few of its words in use: **D** (`duckdb-093`). Gain over A 1.55-6.4x, B 119-667x, C 119-681x, E 1.56-6.3x, F 1.64-2.2x.
- use: a new dictionary for each batch: **E** (`duckdb-093`). Gain over A 0.84-18x, B 0.99-40x, C 1.00-42x, D 0.87-2.1x, F 0.99-2.2x. Slower than A in "1000 texts of about 12 bytes, a new dictionary for each batch" (compiled for plain x86-64), D in "1000 texts of about 12 bytes, a new dictionary for each batch" (compiled for plain x86-64).
- Anything else: **D** (`duckdb-093`), the best over all measured cases without special needs.

## Notes

- See the path `dictionaries-merged-into-one` if the parts must end up with one common dictionary.
- B and C also work on words that no row uses: the work must not fail or have effects there.
- C, D and E: hold the dictionary while its results are kept; a new one at the same address would get old results.
