# Map from small codes

Problem: A map from small whole numbers to values.

## Versions

- **A**: a hash table
- **B** `duckdb-001`: an array with a place for every code
- **C** `tantivy-070`: pages of an array, made when needed; a hash table if they are thin
- **D** `entt-049`: an array of places and packed pairs
- **E** `luajit-004`: an array for the dense part and a hash table for the rest

## Go straight to

- hits: a tenth of the codes or more in use: **B** (`duckdb-001`). Gain over A 4.0-15x, C 1.09-14x, D 1.60-4.4x, E 0.70-6.5x. Slower than E in "all codes, put in rising order, lookups" (compiled with AVX-512).
- hits: about one code in 1,000 in use; use: the table is filled often: **A**. Gain over B 87-88x, C 1.73-1.83x, D 86-89x, E 1.31-1.33x.
- hits: about one code in 1,000 in use; use: the table is asked often: **B** (`duckdb-001`). Gain over A 2.2-3.8x, C 2.2-3.8x, D 1.55-2.3x, E 2.3-3.9x. The array takes far more memory than the hash table here.
- use: memory counts, and nobody knows how many codes will come (fewest bytes): **E** (`luajit-004`). Gain over A 1.00-4.0x, B 0.95-122x, C 0.96-4.0x, D 2.4-123x.
- Anything else: **B** (`duckdb-001`), the best over all measured cases without special needs.

## Notes

- See the path `few-records-for-many-numbers` if the program also loops over all entries.
- See the path `totals-by-a-short-key` if values are added up by key.
