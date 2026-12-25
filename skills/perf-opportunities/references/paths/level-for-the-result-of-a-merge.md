# Level for the result of a merge

Problem: A store with levels of growing size has merged all its files; choose the level for the result.

Search words: lsm, compaction, placement

## Versions

- **A**: the highest level of the inputs; later merges rewrite the files one by one
- **B** `rocksdb-018`: the highest level of the inputs; a file moves down without a rewrite if nothing lies below it
- **C** `rocksdb-018` + `scylladb-012`: the level whose limit fits the size of the result
- **D** `rocksdb-018`: always the last level
- **E** `rocksdb-018` + `rocksdb-022`: the highest level of the inputs; the limits of the levels follow from the size of the last one
- **F** `rocksdb-018` + `scylladb-012` + `rocksdb-022`: the level that fits the size, and limits that follow from the last one

## Go straight to

- use: the files written later count (fewest files written): **D** (`rocksdb-018`). Gain over A 1.00-5.7x, B 1.00-5.7x, C 1.00-2.1x, E 1.00-5.5x, F 1.00-2.3x.
- use: the levels that a read must visit count (fewest levels per read): **F** (`rocksdb-018` + `scylladb-012` + `rocksdb-022`). Gain over A 0.93-1.28x, B 0.93-1.28x, C 0.93-1.27x, D 0.93-1.40x, E 0.76-1.28x. Slower than E in "60 files, inputs up to the level above it, a quarter as much added (levels per read)" (compiled for plain x86-64).

## Notes

- See the path `small-files-that-live-briefly` if the first small files are the problem, before any level.
- The numbers are counted in a model of the levels with keys at random, not timed.
