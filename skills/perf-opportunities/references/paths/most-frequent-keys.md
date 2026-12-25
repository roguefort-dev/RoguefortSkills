# Most frequent keys

Problem: Find the most frequent keys of a long stream.

Search words: heavy hitters, space saving, count-min sketch, frequency

## Versions

- **A**: a hash map with an exact count for each key
- **B** `dragonfly-015`: 2 rows of 256 cells with a key and a count; another key lowers the count with a probability that falls as the count grows. Not exact.
- **C** `dragonfly-015`: the same with 1 row of 512 cells. Not exact.
- **D** `dragonfly-015`: the same with 4 rows of 1,024 cells. Not exact.
- **E** `duckdb-017`: 256 counters in order of their count; a new key takes over the smallest one. Not exact.
- **F** `duckdb-017`: the same, with a small table of counts in front that keeps rare keys out. Not exact.
- **G** `redis-082`: 8 bits in the entry that each key has anyway, raised with falling probability. Not exact.

## Go straight to

- size: about 10,000 different keys: **A**. Gain over B 2.8-3.1x, C 1.54-1.63x, D 4.6-5.1x, E 13-18x, F 10-14x, G 1.17-1.54x.
- size: about a million different keys; shape: some keys much more frequent than others: **C** (`dragonfly-015`). Gain over A 1.57-6.6x, B 1.41-1.63x, D 2.4-3.1x, E 6.5-10x, F 2.4-5.0x, G 1.93-3.8x.
  - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- With one row, two frequent keys that share a cell push each other out; two rows make that rare.
- The 8 bits in the entry are for keys that are stored anyway: the time to enter the keys is not in the numbers. The search for the entry is in them, though a store makes it anyway.
- Not exactly the same result: within estimates: the small tables find most of the frequent keys, not always all of them, and their counts are too low or too high.
