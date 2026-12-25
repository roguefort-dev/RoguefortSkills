# Lookup in a table with high byte first

Problem: Search keys in a sorted table of records that is stored with the high byte first.

Search words: byte order, big endian, bswap, font

## Versions

- **A**: all records are turned into native ones when the table is opened, then a binary search
- **B**: all records go into a hash map when the table is opened. Takes more memory.
- **C** `aeron-041`: binary search in the stored bytes; a key is put together byte by byte
- **D** `aeron-041` + `curl-101`: the same, a key is put together with shifts in one expression, which the compiler can join into one load
- **E** `aeron-041`: the search function of the library with a callback that reads the stored key
- **F** `aeron-041`: one unaligned load and a byte swap for each compared key
- **G** `aeron-041` + `hashbrown-058`: one load and a swap down to the last 8 records, which are compared with the wanted key in stored order

## Go straight to

- use: at least as many questions as records for each opening: **B**. Gain over A 1.92-5.1x, C 2.4-7.2x, D 1.94-5.9x, E 2.7-7.3x, F 1.86-5.5x, G 1.73-5.6x.
  - If memory is tight: **A**. Gain over C 1.26-1.44x, D 1.01-1.16x, E 1.39-1.57x, F 0.97-1.14x, G 0.90-1.14x. Slower than G in "100 records, opened and asked 100 times, ns per question" (compiled with AVX-512).
- use: fewer questions than records for each opening: **F** (`aeron-041`). Gain over A 1.39-4120x, B 7.7-821x, C 1.17-1.32x, D 1.02-1.07x, E 1.16-1.37x, G 0.97-1.09x.
- Anything else: **F** (`aeron-041`), the best over all measured cases without special needs. Gain over A 0.88-4120x. Slower than A in "100 records, opened and asked 10000 times, ns per question" (compiled with AVX-512).

## Notes

- See the path `one-field-of-all-records-high-byte-first` if all records are read in a row.
- Test the length of the table once when it is opened, so that no search reads past its end.
- Each key must stand in the table once, else the versions can find different records.
- Measured with room for the native records and the map that stays from one opening to the next. The first opening also pays for fresh memory in A and B.
- B needs a cheap hash for whole numbers. A hash that resists chosen keys takes away a large part of its gain.
