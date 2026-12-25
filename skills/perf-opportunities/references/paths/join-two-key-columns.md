# Join two key columns

Problem: Join two tables on an integer key.

Search words: hash join, radix

## Versions

- **A**: a hash map from each key to a list of row numbers
- **B** `brotli-002`: a table of buckets; rows of the same bucket are linked through one array, keys are compared in the build column
- **C** `brotli-002`: the same, looked up in blocks with prefetch hints
- **D** `brotli-002`: the same table, with a bitmap of hashed keys in front that is asked first
- **E** `meshopt-078`: row numbers and keys ordered by bucket in one array
- **F** `brotli-002`: the slot of the table holds key and first row; further rows of the same key are linked through one array
- **G** `brotli-002` + `duckdb-012`: the same, and the links are not read at all if no key repeats
- **H** `meshopt-078`: each key gets a number; the row numbers lie in one array ordered by it, so that a key has one range
- **I**: both sides sorted by key and merged
- **J** `duckdb-001`: an array over the range of the keys, indexed by the key

## Go straight to

- shape: keys repeat (about 8 rows for each): **H** (`meshopt-078`). Gain over A 1.59-3.5x, B 1.44-3.4x, C 1.26-3.1x, D 1.69-3.6x, E 1.05-1.79x, F 1.04-2.0x, G 0.91-2.0x, I 2.4-4.8x.
- shape: unique keys; hits: few rows find a partner: **D** (`brotli-002`). Gain over A 4.4-18x, B 0.93-1.45x, C 0.76-1.81x, E 1.25-2.1x, F 1.19-2.2x, G 1.21-2.1x, H 1.57-3.0x, I 4.6-12x. Slower than C in "20000 x 20000, unique, 5% match" (compiled with AVX-512).
- shape: unique keys that lie close together in value; hits: most rows find a partner: **J** (`duckdb-001`). Gain over A 8.1-30x, B 0.88-1.69x, C 0.92-2.7x, D 1.18-2.2x, E 1.44-2.7x, F 1.21-2.3x, G 0.67-2.1x, H 1.99-3.7x, I 6.2-18x. Slower than B in "20000 x 20000, unique dense, 100% match" (compiled with AVX-512), G in "20000 x 20000, unique dense, 100% match" (compiled with AVX-512).
- shape: unique keys far apart; hits: most rows find a partner; size: up to tens of thousands of rows to build from, or many more to look up: **G** (`brotli-002` + `duckdb-012`). Gain over A 6.1-29x, B 1.15-1.70x, C 0.95-2.5x, D 1.36-2.2x, E 1.45-3.3x, F 1.12-2.0x, H 1.77-3.7x, I 0.85-10x. Slower than I in "100 x 2000, unique sorted, 100% match" (compiled with AVX-512).
- shape: unique keys far apart; hits: most rows find a partner; size: hundreds of thousands of rows on both sides: **B** (`brotli-002`). Gain over A 13x, C 1.59-1.76x, D 1.13-1.19x, E 1.69-1.79x, F 1.44-1.48x, G 1.35-1.41x, H 2.3-2.4x, I 3.5-3.7x.
- Anything else: **G** (`brotli-002` + `duckdb-012`), the best over all measured cases without special needs. Gain over A 0.97-40x.

## Notes

- See the path `group-items-by-key` if only one table is grouped and read by key.
- See the path `items-of-each-key-read-in-order` if the lists of all keys are read one after the other and nothing is looked up.
- The array over the range of the keys (`duckdb-001`) needs a range that is not much larger than the number of rows.
- Not exactly the same result: within the order of the pairs: all versions find the same ones.
