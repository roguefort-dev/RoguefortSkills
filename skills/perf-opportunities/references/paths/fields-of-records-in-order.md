# Fields of records in order

Problem: Find the column number for the name of every field, record after record.

Search words: json, expected order, schema, perfect hash

## Versions

- **A**: the general hash table of the library
- **B**: a flat hash table with a short hash function
- **C** `lz4-004`: the name of the next column is compared first; after the first known name out of order only the table is asked
- **D** `lz4-004`: the same, but the guess goes on behind each name that the table finds
- **E** `dragonfly-006`: a list of names, searched from the front, length first
- **F** `dragonfly-006` + `lz4-004`: the list is searched from the expected place on and once around
- **G** `duckdb-094`: for each place in the record, the column that stood there in the record before is compared first

## Go straight to

- size: about 4 columns: **E** (`dragonfly-006`). Gain over A 2.3-7.0x, B 1.45-2.3x, C 1.03-2.2x, D 1.00-1.54x, F 1.00-1.16x, G 1.07-1.63x.
- size: 20 or more columns; order: mostly the order of the columns, some left out or swapped: **D** (`lz4-004`). Gain over A 2.2-6.5x, B 1.63-2.4x, C 1.03-2.3x, E 1.30-7.0x, F 0.91-1.16x, G 1.04-1.79x.
- size: 20 or more columns; order: a new order in each record: **C** (`lz4-004`). Gain over A 1.27-1.83x, B 1.00-1.02x, D 1.04-1.08x, E 0.87-0.90x, F 1.34-6.3x, G 1.08-1.11x. Slower than E in "20 columns, a new order each time" (compiled with AVX-512).
- Anything else: **D** (`lz4-004`), the best over all measured cases without special needs. Gain over A 1.22-7.0x.

## Notes

- See the path `fields-of-messages-found-by-name` if the order of the names tells nothing, or a single message is read.
- C, D and G use the table of B. It holds only the column names. If these come from a stranger too (a header line), its short hash can be attacked: all names fall into one place.
- No two columns may have the same name: the versions would give different ones of them.
- G keeps one place for each field of a record: test that a record does not hold more fields than there are places.
- E and F go through the whole list for each unknown name.
