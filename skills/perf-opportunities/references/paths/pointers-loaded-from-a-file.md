# Pointers loaded from a file

Problem: A file holds tables of pointers into the same file; after loading, the program needs them as addresses of this run.

Search words: relocation, self-relative, mmap, fixup, position independent

## Versions

- **A**: full addresses, and a list of two bytes for each place that must be corrected
- **B** `clickhouse-055`: full addresses, and a bit for each word that must be corrected
- **C** `filament-038`: the distance to the pointer before, in groups of 7 bits, 1 to 4 bytes; the table is filled at the start
- **D** `filament-038`: a list of different targets and for each pointer its number in this list; the table is filled at the start
- **E** `postgresql-068`: 32-bit offsets that stay as they are; each use adds the base. Not if other code needs real addresses in the table.

## Go straight to

- use: the bytes in the file count (fewest bytes a pointer): **C** (`filament-038`). Gain over A 2.7-9.6x, B 2.2-7.8x, D 1.04-6.7x, E 1.06-3.8x.
- use: the time to fill the table with addresses counts: **B** (`clickhouse-055`). Gain over A 1.56-3.7x, C 1.58-13x, D 0.98-2.2x.
- use: most entries are never used after loading: **E** (`postgresql-068`). Gain over A 1.85-7.7x, B 1.36-3.4x, C 1.66-23x, D 1.57-5.9x.
  - If other code needs real addresses in the table: **B** (`clickhouse-055`). Gain over A 1.36-2.6x, C 1.22-8.0x, D 1.16-1.76x.
- use: each entry is used several times after loading: **E** (`postgresql-068`). Gain over A 1.05-1.33x, B 1.02-1.18x, C 1.02-1.85x, D 1.03-1.25x.
  - If other code needs real addresses in the table:
    - Compiled for plain x86-64: **A**. Gain over B 0.90-0.98x, C 0.98-1.45x, D 0.93-0.99x.
    - Compiled with AVX-512 allowed: **B** (`clickhouse-055`). Gain over A 1.00-1.19x, C 0.97-1.71x, D 0.99-1.06x.
- Anything else: **B** (`clickhouse-055`), the best over all measured cases without special needs. Gain over A 1.00-3.7x.

## Notes

- E fills no table, so it has no time in the case that only counts the filling.
- The time to read the file from a disk is not in here; with a slow disk the bytes count more.
- The offsets of E reach 32 GB if targets lie on multiples of 8 bytes, else 4 GB.
- Here every word of the table is a pointer; with other words between them B still needs one bit for each word.
