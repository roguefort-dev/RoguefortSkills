# Map from small codes

Problem: A map from small whole numbers to values.

Search words: dense array, direct address, sparse

## Versions

- **A**: a hash table
- **B** `duckdb-001`: an array with a place for every code. Not if the largest code is not known.
- **C** `tantivy-070`: pages of an array, made when needed; a hash table if they are thin
- **D** `entt-049`: an array of places and packed pairs. Not if the largest code is not known.
- **E** `luajit-004`: an array for the dense part and a hash table for the rest

## Go straight to

- hits: a tenth of the codes or more in use: **B** (`duckdb-001`). Gain over A 4.0-17x, C 1.08-17x, D 1.62-4.2x, E 0.68-12x. Slower than E in "all codes, put in rising order, lookups" (compiled with AVX-512).
  - If the largest code is not known: **E** (`luajit-004`). Gain over A 0.86-11x, C 0.50-11x. Slower than A in "10% at random, build" (compiled for plain x86-64), C in "all codes, put in rising order, build" (compiled with AVX-512).
- hits: about one code in 1,000 in use; use: the table is filled often: **A**. Gain over B 86-88x, C 1.76-1.86x, D 87-88x, E 1.31-1.34x.
- hits: about one code in 1,000 in use; use: the table is asked often: **B** (`duckdb-001`). Gain over A 5.1-5.3x, C 5.1-5.3x, D 2.7-2.8x, E 5.3-5.6x. The array takes far more memory than the hash table here.
  - If the largest code is not known: **A**. Gain over C 1.00x, E 1.02-1.05x.
- use: memory counts, and nobody knows how many codes will come (fewest bytes): **E** (`luajit-004`). Gain over A 1.00-4.0x, B 0.95-122x, C 0.96-4.0x, D 2.4-123x.
- Anything else: **E** (`luajit-004`), the best over all measured cases without special needs. Gain over A 0.75-11x. Slower than A in "0.1% at random, build" (compiled for plain x86-64).

## Notes

- See the path `few-records-for-many-numbers` if the program also loops over all entries.
- See the path `totals-by-a-short-key` if values are added up by key.
- B to E mark a missing entry with one value: if it can be a real value, keep a bit for each code.
- E is laid out when all pairs are known; pairs that come later go into the hash part.
