# Value for scope and name

Problem: Store and find values that belong to a pair of a scope and a name.

Search words: composite key, nested map, intern, symbol table

## Versions

- **A**: a hash map of scopes, which holds a hash map of names for each scope
- **B** `dolphin-125`: one hash map with scope and name joined to one key
- **C** `kafka-044`: the scopes are numbered; an array holds one hash map of names for each. Not if the scopes are not small numbers without large gaps.
- **D**: all pairs with their values in one sorted list; a binary search finds them
- **E** `tantivy-013` + `duckdb-001`: an array with a place for every scope and every name. Not if scopes or names are not small numbers without large gaps. Takes more memory.

## Go straight to

- use: looking up; size: up to 2,000 scopes with 2 to 60 of 1,000 names: **E** (`tantivy-013` + `duckdb-001`). Gain over A 4.8-11x, B 2.7-9.0x, C 2.9-7.2x, D 12-23x.
  - If scopes or names are not small numbers without large gaps: **B** (`dolphin-125`). Gain over A 1.21-1.99x, C 0.78-1.24x, D 1.46-6.2x. Slower than C in "100 scopes with 2 names, looking up" (compiled for plain x86-64).
- use: looking up or filling; size: 20,000 scopes with 2 or 10 names: **B** (`dolphin-125`). Gain over A 1.77-2.5x, C 1.12-1.85x, D 0.90-5.6x.
- use: filling; size: 10 or 60 names for each scope, up to 2,000 scopes: **E** (`tantivy-013` + `duckdb-001`). Gain over A 2.6-17x, B 1.29-13x, C 1.96-15x, D 1.01-8.0x.
  - If scopes or names are not small numbers without large gaps: **D**. Gain over A 1.57-2.7x, B 1.04-2.1x, C 1.27-2.4x.
- use: filling; size: 2 names for each scope, up to 2,000 scopes: **D**. Gain over A 3.0-3.4x, B 1.64-2.1x, C 1.27-1.62x, E 2.4-4.0x.
- Anything else: **B** (`dolphin-125`), the best over all measured cases without special needs. Gain over A 1.21-2.5x.

## Notes

- Weigh both: D was the slowest to look up in every case, so it fits only what is built often and seldom asked.
- Memory for each value: E 2,000 bytes with 2 of 1,000 names in use, 400 with 10 and 67 with 60; the maps 18 to 56 bytes. With 20,000 scopes E would need 80 MB and was not run.
- B cannot list the names of one scope without going through everything; the others can.
- E needs a mark for "no value"; here it is 0.
- Measured with a cheap hash. With a slow one each look-up of A costs two hashes, of B and C one.
- D needs every pair once. If a pair comes twice, the search finds either of the two values, and the maps and the array keep the last one.
- The maps were filled without being told how many values will come; the list and the array were made in their full size.
