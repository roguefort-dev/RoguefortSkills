# Events of many sources in order

Problem: Many state machines each report matches in rising order; give out all matches in order of place.

Search words: k-way merge, regex, priority queue, automaton

## Versions

- **A**: a heap: the earliest is taken out, its machine is loaded, moved on by one match, stored, and put back
- **B** `rocksdb-006`: the root of the heap is overwritten and sinks once
- **C** `rocksdb-006` + `clickhouse-010`: the same, and the first machine goes on until the second one is due
- **D** `clickhouse-009`: a sorted array instead of the heap
- **E** `clickhouse-009` + `clickhouse-010`: a sorted array, and the first machine goes on until the second one is due
- **F** `tigerbeetle-003`: a tree of losers

## Go straight to

- shape: one machine reports most matches: **C** (`rocksdb-006` + `clickhouse-010`). Gain over A 6.2-8.6x, B 5.6-8.6x, D 6.2-8.5x, E 0.99-1.05x, F 6.2-8.2x.
- size: 2 machines, or 12 whose matches come in bursts; shape: no machine reports most matches: **C** (`rocksdb-006` + `clickhouse-010`). Gain over A 1.35-7.0x, B 1.32-6.9x, D 1.37-6.9x, E 1.00-1.09x, F 1.31-6.7x.
- size: 12 machines with evenly mixed matches, or 200; shape: no machine reports most matches: **F** (`tigerbeetle-003`). Gain over A 1.44-2.0x, B 1.13-1.52x, C 1.22-1.58x, D 1.55-2.7x, E 1.51-2.8x.
- Anything else: **C** (`rocksdb-006` + `clickhouse-010`), the best over all measured cases without special needs. Gain over A 1.04-8.6x.

## Notes

- See the path `merge-sorted-inputs` if the inputs are sorted rows in memory, and moving on to the next row costs almost nothing.
- See the path `merge-blocks-that-rarely-overlap` if whole blocks of rows can be copied.
- See the path `merge-runs-of-plain-numbers` if plain numbers in memory are merged.
- See the path `names-in-stacked-tables-with-deletions` if newer tables hide or delete entries of older ones.
- Not exactly the same result: within the order of matches at the same place.
