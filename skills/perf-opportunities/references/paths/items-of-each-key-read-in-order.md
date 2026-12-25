# Items of each key read in order

Problem: Go through the lists of items of all keys, one key after the other.

Search words: csr, counting sort, linked list, multimap

## Versions

- **A**: each key has a list with memory of its own
- **B**: linked lists: one array of heads and one of links, filled from the back
- **C** `brotli-002`: linked lists with heads and links in one array
- **D** `meshopt-078` + `duckdb-021`: one array with all items ordered by key, and the start place of each key

## Go straight to

- size: any: **D** (`meshopt-078` + `duckdb-021`). Gain over A 1.03-3.3x, B 1.29-21x, C 1.34-22x.

## Notes

- See the path `group-items-by-key` for the time to build the lists.
