# Parts and slots from one hash

Problem: Split keys into parts by a hash and build a hash table for each part.

Search words: radix partition, hash join, scatter

## Versions

- **A**: the top bits of the hash give the part, and the same top bits give the slot
- **B** `duckdb-134`: the bits that gave the part are shifted out; the next ones give the slot
- **C** `duckdb-134` + `folly-061`: the top bits give the part, the lowest bits the slot
- **D** `duckdb-134`: the hash is mixed once more for the slot

## Go straight to

- size: one part: **A**. Gain over B 1.01-1.07x, C 0.98-1.00x, D 1.07-1.15x.
- size: 16 parts or more: **B** (`duckdb-134`). Gain over A 4.5-35x, C 0.94-0.99x, D 1.02-1.10x.
- Anything else: **B** (`duckdb-134`), the best over all measured cases without special needs. Gain over A 0.94-35x.

## Notes

- See the path `count-keys-in-threads` if several threads count the keys.
- See the path `table-of-keys-built-and-asked-by-threads` if it is open how several threads share the building of one table.
- The bits for the part and the bits for the slot together must fit into the good bits of the hash.
- The lowest bits are good only if the hash mixes them well; a plain multiplication does not.
- Parts are never equally full: give each table room for the keys that its part really gets.
