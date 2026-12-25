# Entries of different age in a side table

Problem: A table refers to objects of different age; a frequent pass wants only the entries of young objects.

Search words: remembered set, dirty, garbage collector

## Versions

- **A**: the age of every entry is tested
- **B** `dotnet-035`: the youngest age of each block of 64 entries is kept, and blocks that are too old are skipped
- **C** `pebble-041`: a bit for each young entry, with a summary bit for each word
- **D** `haproxy-012`: a bit for each young entry, all words are visited
- **E** `rocksdb-004`: new entries are also appended to a list, and the pass goes through the list only

## Go straight to

- order: new entries at random places: **E** (`rocksdb-004`). Gain over A 0.98-46x, B 1.03-7.7x, C 1.06-1.65x, D 1.01-2.0x.
- order: new entries next to each other; rate: a few in a thousand or fewer: **E** (`rocksdb-004`). Gain over A 20-44x, B 1.86-3.1x, C 1.02-1.48x, D 1.59-1.86x.
- order: new entries next to each other; rate: one in 20 to one in 250 of all entries: **B** (`dotnet-035`). Gain over A 2.1-15x, C 0.82-1.90x, D 1.02-1.81x, E 0.85-2.4x. Slower than C in "1048576 entries, 4000 new ones a round next to each other" (compiled for plain x86-64), E in "1048576 entries, 4000 new ones a round next to each other" (compiled for plain x86-64).
- Anything else: **E** (`rocksdb-004`), the best over all measured cases without special needs. Gain over A 0.98-46x.

## Notes

- Not exactly the same result: within the order of the visits: E goes through new entries in the order in which they came.
