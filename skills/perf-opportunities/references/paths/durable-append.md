# Durable append

Problem: Append records of 200 bytes to a log, each one safe on the disk before the next.

Search words: wal, fsync, write-ahead log, preallocate, journal

## Versions

- **A**: write, then a sync call; the file grows
- **B** `tigerbeetle-124`: the same, but the file is filled with zeros before. Not if the log cannot be laid out before.
- **C** `tigerbeetle-115`: the file is opened as write-through, no sync call; the file grows. Not if the disk may ignore the write-through flag.
- **D** `tigerbeetle-115` + `tigerbeetle-124`: opened as write-through, and the file is filled with zeros before. Not if the log cannot be laid out before. Not if the disk may ignore the write-through flag.
- **E** `tigerbeetle-115` + `tigerbeetle-124`: the same, and whole sectors are written past the cache of the system. Not if the log cannot be laid out before. Not if the disk may ignore the write-through flag.

## Go straight to

- use: every record must be safe before the next one is written: **D** (`tigerbeetle-115` + `tigerbeetle-124`). Gain over A 63-78x, B 62-77x, C 2.1-2.2x, E 1.08-1.11x.
  - If the log cannot be laid out before: **C** (`tigerbeetle-115`). Gain over A 30-36x.
    - If the disk may ignore the write-through flag: **A**.

## Notes

- See the path `large-value-in-a-commit` if one large value is written, and it must also reach its place in a data file.
- See the path `small-commit-record-behind-its-data` if a record may be written only after the blocks that it names.
- First ask whether records may wait for each other, as when many clients write at once: collect them and force them with one write, opened and laid out as in D. Already with 8 records for each write this saves more than any version here.
- If the last moments may be lost in a crash, write without force and let a second thread call sync at fixed times.
- In a file that was filled before, the end of the log is not the end of the file: each record needs a length and a checksum.
- Measured on Windows with one NVMe disk; test the write-through flag on your own system.
