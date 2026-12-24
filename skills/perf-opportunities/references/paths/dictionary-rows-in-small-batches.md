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

- the same dictionary for many batches, up to a few thousand words: **C** (`duckdb-067` + `duckdb-093`). Faster than A 16-23x, B 1.14-17x, D 2.1-2.4x, E 0.97-1.02x, F 1.14-17x.
- the same long dictionary, all its words in use over time: **C** (`duckdb-067` + `duckdb-093`). Faster than A 13-15x, B 950-1347x, D 2.9-4.7x, E 13-15x, F 24-36x.
- a long dictionary of which a batch or the column uses few words: **D** (`duckdb-093`). Faster than A 1.55-6.4x, B 119-667x, C 119-681x, E 1.56-6.3x, F 1.64-2.2x.
- a new dictionary for each batch: **E** (`duckdb-093`). Faster than A 0.84-18x, B 0.99-40x, C 1.0-42x, D 0.87-2.1x, F 0.99-2.2x. Slower in some cases than A (most in "1000 texts of about 12 bytes, a new dictionary for each batch", plain x86-64), D (most in "1000 texts of about 12 bytes, a new dictionary for each batch", plain x86-64).
