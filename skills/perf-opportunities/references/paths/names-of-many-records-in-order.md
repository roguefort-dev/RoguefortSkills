# Names of many records in order

Problem: Make the sorted list of the different names that occur in many records.

Search words: distinct

## Versions

- **A**: each name is searched by halving in a sorted list and put in if it is new
- **B** `mold-015`: a hash set drops the repeats; the different names are sorted once
- **C** `mold-015` + `abseil-061`: the same, with a table that compares 16 marks of a byte at once
- **D** `mold-015` + `duckdb-105`: the same, and the sort compares eight bytes of each name as a number first
- **E** `rocksdb-004`: all names are appended, sorted once, and repeats dropped
- **F** `rocksdb-004` + `duckdb-105`: the same, and the sort compares eight bytes of each name as a number first
- **G**: an ordered tree

## Go straight to

- rate: up to about a third of the names are different: **B** (`mold-015`). Gain over A 1.58-6.1x, C 0.94-1.83x, D 0.82-1.82x, E 1.49-3.9x, F 1.09-3.0x, G 1.85-4.0x. Slower than D in "200 records, 30% different" (compiled for plain x86-64).
- rate: nearly all names are different: **F** (`rocksdb-004` + `duckdb-105`). Gain over A 3.8-18x, B 3.1-3.8x, C 3.3-3.8x, D 2.2-3.0x, E 1.55-2.4x, G 2.4-2.9x.
- Anything else: **B** (`mold-015`), the best over all measured cases without special needs. Gain over A 1.10-6.1x.

## Notes

- The eight bytes must begin behind the part that all names share, or they decide nothing; names that are equal there still need the full comparison.
- The order is that of the bytes. For an order by the rules of a language the first eight bytes must come from the sort key of that language.
