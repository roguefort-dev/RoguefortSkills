# Entries ordered by a hash

Problem: Find a name in a long list that is sorted by the hash of the names.

Search words: interpolation search, uniform

## Versions

- **A**: a binary search that hashes both names at each comparison
- **B**: the wanted name is hashed once, the listed name at each comparison
- **C** `pebble-047`: the hash is stored with each entry beside a field for the kind
- **D** `pebble-047` + `scylladb-067`: the same without the kind, which is the same for all entries
- **E** `pebble-047`: the hashes stand in an array of their own
- **F** `pebble-047`: the same, and the search has no branches
- **G** `rocksdb-014`: the place is guessed from the hash, then the search goes on near by
- **H** `scylladb-053`: a table with the top bits of the hash as index gives the range to search

## Go straight to

- size: 1,000 names: **F** (`pebble-047`). Gain over A 7.1-7.3x, B 6.0x, C 3.4x, D 3.3x, E 2.6x, G 3.0-3.3x, H 1.00-1.04x.
- size: 100,000 names or more: **H** (`scylladb-053`). Gain over A 12-14x, B 10-13x, C 5.1-5.9x, D 4.4-4.9x, E 3.0-3.7x, F 1.80-3.9x, G 3.7-4.2x.
- Anything else: **H** (`scylladb-053`), the best over all measured cases without special needs. Gain over A 7.0-14x.

## Notes

- See the path `owner-of-a-place-among-equal-parts` if the hash only has to name one of a few equal parts.
- Names with equal hashes stand next to each other and must be compared as texts.
- The guess and the table need hashes that are spread evenly.
- Compare the name at the place that is found with the wanted one. If the wanted name is not in the list, the versions stop at different neighbours, some of them behind the last entry.
