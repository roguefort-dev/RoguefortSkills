# Commit several parts

Problem: Write a commit that has several parts (record, summary, mark) so that after a crash it is there as a whole or not at all.

Search words: fsync, transaction, atomic commit, write-ahead log, checksum

## Versions

- **A**: a sync after the record, one after the summary and one after the mark
- **B**: record and summary, one sync, then the mark and a second sync
- **C** `tigerbeetle-121`: all parts in one write, a checksum over them serves as the mark, one sync
- **D**: all parts written, no sync. Not if a commit that was reported as done must survive a crash of the machine.

## Go straight to

- size: any: **D**. Gain over A 132-141x, B 87-92x, C 43-46x.
  - If a commit that was reported as done must survive a crash of the machine: **C** (`tigerbeetle-121`). Gain over A 3.1x, B 2.0x.

## Notes

- See the path `many-inserts-in-one-commit` if there are many small commits one after the other.
- See the path `large-value-in-a-commit` if a commit carries a value of many kilobytes.
- See the path `small-commit-record-behind-its-data` if the data go to free places of a file and a small record names the new state.
- C: on start, the reader must check the checksum of the last commit and drop it if it is wrong.
- D keeps the data if only the program dies. After a crash of the machine even an older commit may be damaged while a newer one is there, so it needs the checksum as well.
- Not exactly the same result: within what a crash of the machine leaves: D can lose or damage the last commits, the others lose none that was reported as done.
