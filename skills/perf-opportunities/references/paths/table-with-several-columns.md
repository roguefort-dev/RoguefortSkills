# Table with several columns

Problem: Keep a table with four columns of 8, 4, 4 and 1 bytes: add rows, add up one column, read whole rows.

Search words: soa, columnar, struct of arrays, alignment

## Versions

- **A**: a growing list for each column, each with its own length and capacity
- **B** `bevy-082`: one length and one capacity for the table, and a block of memory for each column
- **C** `oxc-087` + `bevy-082`: one block of memory with the columns behind each other, the widest type first
- **D**: one list of whole rows. Not if a loop over one column must read nothing else.

## Go straight to

- use: rows are added; size: up to about 10,000 rows in a table: **D**. Gain over A 1.56-4.4x, B 1.11-3.5x, C 0.95-2.4x.
  - If a loop over one column must read nothing else: **C** (`oxc-087` + `bevy-082`). Gain over A 1.46-3.8x, B 1.15-2.5x.
- use: rows are added; size: about a million rows in a table: **B** (`bevy-082`). Gain over A 1.11-1.22x, C 1.09-1.29x, D 1.06-1.25x.
- use: one column is added up; size: 100 rows or more in a table: **A**. Gain over B 0.97-1.00x, C 0.99-1.10x, D 1.50-9.5x.
- use: whole rows are read at random places: **D**. Gain over A 1.41-1.87x, B 1.17-1.65x, C 1.23-1.41x.
  - If a loop over one column must read nothing else: **B** (`bevy-082`). Gain over A 1.13-1.21x, C 0.75-1.14x. Slower than C in "2000 x 4 rows, whole rows at random" (compiled with AVX-512).
- use: the memory of a table without its rows counts (fewest bytes): **C** (`oxc-087` + `bevy-082`). Gain over A 6.0x, B 3.0x.
- Anything else: **C** (`oxc-087` + `bevy-082`), the best over all measured cases without special needs. Gain over A 0.86-3.8x. Slower than A in "1 x 1000000 rows, growing" (compiled for plain x86-64).

## Notes

- See the path `entity-moved-to-another-table` if rows move from one table to another.
- C has to move every column to a new place when it grows.
- When one column is added up, A, B and C run the same loop over the same kind of memory; small differences between them there are no reason to choose.
