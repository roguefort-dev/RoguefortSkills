# Distinct items in order with counts

Problem: List the different items in the order in which they first occur, each with its number.

Search words: dictionary encoding, palette

## Versions

- **A**: a set is asked, then the item is put into it; a map counts
- **B**: the insertion into the set tells whether the item is new; a map counts
- **C** `libjxl-018`: only the map: a counter that has just become 1 means a new item
- **D**: the map holds the place in the output list, and the count stands there beside the item
- **E** `duckdb-001`: an array of counters with a place for each possible value; 1 means a new item

## Go straight to

- shape: whole numbers from a range not much larger than the list: **E** (`duckdb-001`). Gain over A 4.3-6.6x, B 4.2-8.1x, C 2.9-4.1x, D 2.9-5.0x.
- shape: whole numbers from a wide range: **C** (`libjxl-018`). Gain over A 1.63-1.82x, B 1.58-1.74x, D 0.99-1.35x, E 17-18x.
- shape: texts: **D**. Gain over A 1.69-2.1x, B 1.69-2.0x, C 1.00-1.32x.
- Anything else: **C** (`libjxl-018`), the best over all measured cases without special needs. Gain over A 1.36-1.82x.

## Notes

- E needs the largest value before it starts. Clearing its array costs time for each possible value.
- In C and E a counter that wraps round to 1 would report its item a second time: it must be wide enough for the length of the list.
