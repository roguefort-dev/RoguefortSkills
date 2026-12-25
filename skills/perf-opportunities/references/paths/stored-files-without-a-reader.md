# Stored files without a reader

Problem: Find the stored entries to which no link refers; the links are texts, and each names its target.

Search words: garbage collection, content-addressed, mark and sweep

## Versions

- **A**: for each entry all links are read and compared
- **B**: for each entry the links are read until the first one that names it
- **C** `redis-003`: the targets of all links go into a hash set with the safe hash of the library; then each entry is looked up
- **D** `redis-003` + `envoy-015`: the same with a cheap hash. Not if somebody else can choose the names.
- **E** `redis-003` + `envoy-015`: the entries asked for go into a hash map; each link strikes its target out, and the walk ends when the map is empty. Not if somebody else can choose the names.
- **F** `mgba-197` + `redis-003` + `envoy-015`: the same, with a field of 4,096 bits that is tested before the map. Not if somebody else can choose the names.
- **G** `kafka-011`: entries and targets are sorted, then both lists are walked once
- **H** `kafka-044` + `duckdb-001`: each link sets a bit at the number of its target; the bits that stay 0 are the answer. Not if the links do not carry the number of their target.

## Go straight to

- size: 200 to 100,000 links; hits: about 5 entries are asked for: **H** (`kafka-044` + `duckdb-001`). Gain over A 20-42x, B 9.8-13x, C 50-101x, D 27-61x, E 17-19x, F 3.0-5.9x, G 63-182x.
  - If the links do not carry the number of their target: **F** (`mgba-197` + `redis-003` + `envoy-015`). Gain over A 4.3-8.4x, B 2.1-3.5x, C 11-22x, D 5.7-13x, E 3.0-6.4x, G 13-35x.
    - If somebody else can choose the names: **B**. Gain over A 1.80-3.5x, C 4.4-8.1x, G 5.5-14x.
- size: 200 to 100,000 links; hits: all entries are asked for: **H** (`kafka-044` + `duckdb-001`). Gain over A 158-3212x, B 81-1455x, C 43-59x, D 24-35x, E 24-29x, F 25-29x, G 57-89x.
  - If the links do not carry the number of their target: **E** (`redis-003` + `envoy-015`). Gain over A 6.2-131x, B 3.2-59x, C 1.62-2.2x, D 0.91-1.27x, F 0.98-1.04x, G 2.1-3.5x.
    - If somebody else can choose the names: **C** (`redis-003`). Gain over A 3.6-60x, B 1.83-27x, G 1.29-1.63x.
- Anything else: **C** (`redis-003`), the best over all measured cases without special needs. Gain over A 0.38-60x. Slower than A in "4000 links, 5 entries asked" (compiled for plain x86-64).

## Notes

- See the path `first-record-that-covers-each-item` if each item has to be found in a list of ranges.
- See the path `one-of-many-allowed-combinations` if several parts of a name together must be in a list.
- Whoever chooses the names can make them collide in a cheap hash, and the table then gets very slow.
- The time to give the links their numbers is not in the time of H.
- An entry must not be deleted if a link to it can be added between the search and the deletion.
