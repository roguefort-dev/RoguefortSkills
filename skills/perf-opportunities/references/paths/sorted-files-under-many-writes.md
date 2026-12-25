# Sorted files under many writes

Problem: Keep sorted files of keys and values on disk while values are written again and again.

Search words: lsm, compaction, leveled, tiered, write amplification

## Versions

- **A**: levels, each ten times as large as the one before; a file is merged into the next level
- **B** `rocksdb-017`: four files of about one size are merged into one of the next size
- **C** `rocksdb-034`: values go once to a log of values; the levels hold keys and references; the log is cleaned when half of it is dead

## Go straight to

- use: as few bytes written as possible; size: values of about 50 bytes (fewest bytes per byte of the caller): **B** (`rocksdb-017`). Gain over A 1.54x, C 1.32x.
- use: as few bytes written as possible; size: values of 1,000 bytes or more; order: keys at random (fewest bytes per byte of the caller): **C** (`rocksdb-034`). Gain over A 3.5-4.0x, B 2.2-2.6x.
- use: as few bytes written as possible; order: most writes go to a few keys (fewest bytes per byte of the caller): **B** (`rocksdb-017`). Gain over A 1.23x, C 1.17-2.6x.
- use: as little room on disk as possible (fewest bytes per valid byte): **A**. Gain over B 1.32-1.87x, C 1.58-2.1x.
- use: few places to look for a key (fewest sorted files or levels, and the log): **A**. Gain over B 1.67-1.83x, C 1.17x.

## Notes

- See the path `choice-of-files-to-merge` for which of the files to merge next.
- Nothing was timed: a model counts bytes and files for 300,000 writes to 60,000 keys, which fill only two levels in A. The log for crashes is left out in all versions.
- Scans over a range of keys need one more read for each value in C; they were not counted.
