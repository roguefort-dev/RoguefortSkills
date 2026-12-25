# Dictionary rows in small batches

Problem: Work out something for each row (a hash, a length) of a dictionary column that comes in small batches.

Search words: distinct, dictionary vector

## Versions

- **A**: the work is done for each row
- **B** `duckdb-067`: once for each word of the dictionary, for every batch again
- **C** `duckdb-067` + `duckdb-093`: the results are kept while the dictionary stays the same
- **D** `duckdb-093`: kept, each word worked out when a row first needs it
- **E** `duckdb-093`: kept, row by row if the dictionary is longer than the batch
- **F** `datafusion-093`: words not in use dropped, then once for each word

## Go straight to

- size: up to a few thousand words; use: the same dictionary for many batches: **E** (`duckdb-093`). Gain over A 16-23x, B 1.15-17x, C 0.98-1.01x, D 2.0-2.5x, F 1.15-17x.
- size: far more words than rows in a batch; use: the same dictionary, all its words in use over time: **C** (`duckdb-067` + `duckdb-093`). Gain over A 16-24x, B 1128-1661x, D 1.96-4.2x, E 16-24x, F 27-46x.
- size: far more words than rows in a batch; use: the same dictionary, only few of its words in use: **D** (`duckdb-093`). Gain over A 1.56-6.8x, B 127-706x, C 129-738x, E 1.58-6.8x, F 1.75-2.0x.
- use: a new dictionary for each batch: **E** (`duckdb-093`). Gain over A 0.92-18x, B 0.99-66x, C 1.00-67x, D 0.97-2.2x, F 1.00-2.5x.
- Anything else: **D** (`duckdb-093`), the best over all measured cases without special needs. Gain over A 0.70-12x. Slower than A in "100000 texts of about 12 bytes, a new dictionary for each batch" (compiled with AVX-512).

## Notes

- See the path `dictionaries-merged-into-one` if the parts must end up with one common dictionary.
- See the path `counts-over-parts-with-own-dictionaries` if equal texts are counted over all parts.
- See the path `text-test-on-coded-rows` if rows are found by a test on their text.
- B and C also work on words that no row uses: the work must not fail or have effects there.
- C, D and E: hold the dictionary while its results are kept; a new one at the same address would get old results.
