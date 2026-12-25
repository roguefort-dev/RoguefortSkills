# Tables with rows of unequal length

Problem: Keep many small tables whose rows have unequal lengths, and read all rows of a table.

Search words: jagged array, csr, flat, slotted page

## Versions

- **A**: every row has the room of the longest row of the worst table. Takes more memory.
- **B** `astcenc-077`: every row has the room of the longest row of its own table
- **C** `duckdb-063`: rows back to back without gaps, an array of offsets

## Go straight to

- size: any; use: time to read all rows of a table: **B** (`astcenc-077`). Gain over A 0.98-1.12x, C 0.97-1.09x.
- size: any; use: memory counts (fewest bytes): **C** (`duckdb-063`). Gain over A 13-18x, B 1.12-10x.

## Notes

- See the path `rows-of-uneven-length-in-threads` if threads share out such rows.
- Offsets of 16 bits reach 65,535 entries for each table.
- One long row makes all rows of its table long in B, but not in C.
