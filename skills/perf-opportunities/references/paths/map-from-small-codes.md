# Map from small codes

Problem: A map from small whole numbers to values.

## Versions

- **A**: a hash table
- **B** `duckdb-001`: an array with a place for every code
- **C** `tantivy-070`: pages of an array, made when needed; a hash table if they are thin
- **D** `entt-049`: an array of places and packed pairs
- **E** `luajit-004`: an array for the dense part and a hash table for the rest

## Go straight to

- a tenth of the codes or more in use: **B** (`duckdb-001`). Faster than A 4.0-15x, C 1.09-14x, D 1.6-4.4x, E 0.7-6.5x. Slower in some cases than E (most in "all codes, put in rising order, lookups", all instructions).
- one code in 1,000, table filled often: **A** (as described above). Faster than B 87-88x, C 1.73-1.83x, D 86-89x, E 1.31-1.33x.
- one code in 1,000, table asked often: **B** (`duckdb-001`). Faster than A 2.2-3.8x, C 2.2-3.8x, D 1.55-2.3x, E 2.3-3.9x. It takes about 120x the memory of the hash table.

## Notes

- When it is not known how many codes will come, `luajit-004` never takes more than about 1.05x the smallest memory.
- If the program also loops over all entries, use the path `few-records-for-many-numbers`.
