# Columns joined by chance of use

Problem: Read the columns of the next group of rows from a distant file, when some columns are needed only if a filter lets a row pass.

Search words: late materialization, predicate pushdown, parquet

## Versions

- **A** `rocksdb-140`: all columns are asked for ahead, neighbours in one request
- **B** `sqlite-041`: each column is asked for at its first use
- **C** `velox-156` + `rocksdb-140`: columns are put into classes by how often they were used; the frequent class ahead, any other class as a whole at the first use of one of its columns
- **D** `velox-156` + `rocksdb-140` + `sqlite-041`: the frequent class ahead, every other column alone at its first use

## Go straight to

- rate: all columns always used: **A** (`rocksdb-140`). Gain over B 1.98-6.9x, C 1.00x, D 1.00x.
- rate: some columns always, most others rarely used; use: about 30 ms to the first byte: **C** (`velox-156` + `rocksdb-140`). Gain over A 2.1-7.7x, B 5.6-23x, D 0.57-2.2x. Slower than D in "10 always, 10 rarely, 30 ms to the first byte, seed 1: waiting for a group" (compiled for plain x86-64).
- rate: some columns always, most others rarely used; use: about 1 ms to the first byte: **D** (`velox-156` + `rocksdb-140` + `sqlite-041`). Gain over A 3.1-29x, B 2.4-32x, C 0.68-3.5x. Slower than C in "5 columns always, 5 half of the time, 10 rarely, 1 ms to the first byte, seed 3: waiting for a group" (compiled for plain x86-64).
- rate: all columns rarely used: **B** (`sqlite-041`). Gain over A 4.8-16x, C 4.2-15x, D 1.04-1.16x.
- rate: nearly all columns used about half of the time: **A** (`rocksdb-140`). Gain over B 1.16-3.9x, C 0.87-1.46x, D 0.95-3.2x. Slower than C in "2 always, 18 half of the time, 1 ms to the first byte, seed 3: waiting for a group" (compiled for plain x86-64).
- rate: any; use: as few bytes as possible (fewest MB): **B** (`sqlite-041`). Gain over A 1.00-36x, C 1.00-16x, D 1.00-1.18x.
- Anything else: **D** (`velox-156` + `rocksdb-140` + `sqlite-041`), the best over all measured cases without special needs. Gain over A 0.31-29x. Slower than A in "2 always, 18 half of the time, 30 ms to the first byte, seed 2: waiting for a group" (compiled for plain x86-64).

## Notes

- See the path `ranges-read-from-a-remote-file` if all wanted parts are known before.
- This is a count in a model (8 requests at a time, 100 MB per second each, 100 ms of work for each group), not a measured time.
- At the start there are no counts: take every column as frequent until some groups have been read.
