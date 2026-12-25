# Small files that live briefly

Problem: Each flush of a store writes a small file, ten files of one size are merged into a larger one and deleted, and now and then all files must be safe on disk.

Search words: lsm, compaction, fsync, syncfs

## Versions

- **A**: every new and every merged file is written to disk at once
- **B** `lucene-137`: new and merged files of up to 5 MB stay in memory until a sync, a merge or a limit for the memory. Takes more memory.
- **C** `tigerbeetle-125`: 20 flushes are held back and written as one file; a sync writes them before. Not if new rows must be found at once and the search cannot look into the rows that wait.

## Go straight to

- rate: a sync after every flush; use: bytes written (fewest per byte flushed): **B** (`lucene-137`). Gain over A 1.05x, C 1.05x.
  - If memory is tight: **A**. Gain over C 1.00x.
- rate: a sync after every 10 flushes or more; use: bytes written (fewest per byte flushed): **B** (`lucene-137`). Gain over A 1.30-2.1x, C 1.04-1.67x.
  - If memory is tight: **C** (`tigerbeetle-125`). Gain over A 1.25x.
    - If new rows must be found at once and the search cannot look into the rows that wait: **A**.
- rate: a sync after every flush; use: number of files (fewest per flush): **B** (`lucene-137`). Gain over A 1.11x, C 1.11x.
  - If memory is tight: **A**. Gain over C 1.00x.
- rate: a sync after every 10 flushes or more; use: number of files (fewest per flush): **B** (`lucene-137`). Gain over A 11-222x, C 1.10-11x.
  - If memory is tight: **C** (`tigerbeetle-125`). Gain over A 10-20x.
    - If new rows must be found at once and the search cannot look into the rows that wait: **A**.

## Notes

- See the path `level-for-the-result-of-a-merge` if the place of a finished merge among the levels is the question.
- Nothing was timed: these are counts of a model with 20,000 flushes of about 50 KB.
- B held up to 5.5 MB in memory with a sync after each flush and up to 48 MB with one after 5,000; C held about 1 MB.
- After a crash every version loses what no sync covered. B makes this more likely to show, since nothing of it has reached the disk.
