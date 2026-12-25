# Large value in a commit

Problem: Commit one large value: it must be safe, and in the end stand in its place in the data file.

Search words: wal, write-ahead log, double write, fsync, transaction

## Versions

- **A**: the value goes into the log, a sync, later it is copied to its place, a second sync
- **B** `duckdb-121`: the value goes straight to its place, a sync, then only its address goes into the log, a second sync

## Go straight to

- size: up to 64 MB; use: the time until the commit is safe counts: **A**. Gain over B 0.98-2.2x.
- size: up to about 64 KB; use: the time until the value is in its place counts: **A**. Gain over B 0.94-1.09x.
- size: 1 MB or more; use: the time until the value is in its place counts: **B** (`duckdb-121`). Gain over A 1.11-2.3x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `commit-several-parts` for the syncs within one commit.
- See the path `durable-append` if small records go to a log one after the other.
- B must write to free space: if it writes over the old value, a crash in between destroys both.
- From 16 MB on, B writes the value once and not twice, and the commit is safe nearly as early.
