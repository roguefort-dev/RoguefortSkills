# Replies that wait for the log

Problem: A server answers commands of many clients; the answer to a write may go out only after the log is on the disk.

Search words: group commit, append only file, fsync, wal, redis

## Versions

- **A**: each write is written to the file and synced before its reply
- **B** `redis-175` + `duckdb-122`: all commands that are ready are carried out, one sync covers their writes, then all replies go out
- **C** `valkey-129`: a second thread syncs; replies to writes are held until their place in the log is safe, all others go out at once. Needs several free threads.

## Go straight to

- use: time for each command; rate: every client writes, 1% to 100% of its commands: **B** (`redis-175` + `duckdb-122`). Gain over A 1.29-64x, C 0.93-1.01x.
- use: wait of a write; rate: every client writes, 1% to 100% of its commands: **B** (`redis-175` + `duckdb-122`). Gain over A 1.54-64x, C 1.00-2.0x.
- use: wait of a read; rate: every client writes, 1% to 10% of its commands: **C** (`valkey-129`). Gain over A 1.37-7.5x, B 1.06-1.19x.
  - On one thread: **B** (`redis-175` + `duckdb-122`). Gain over A 1.28-6.3x.
- use: time for each command, or wait of a read; threads: some clients only read: **C** (`valkey-129`). Gain over A 2487-3490x, B 311-428x.
  - On one thread: **B** (`redis-175` + `duckdb-122`). Gain over A 8.0-8.2x.
- use: wait of a write; threads: some clients only read: **B** (`redis-175` + `duckdb-122`). Gain over A 8.0-8.2x, C 0.94-1.00x.
- Anything else: **B** (`redis-175` + `duckdb-122`), the best over all measured cases without special needs. Gain over A 1.28-64x.

## Notes

- A reply to a read must be held as well if the value was written by a command that is not safe yet; otherwise a client sees a value that a crash takes back. This was not part of the runs.
- Measured with 64 clients that send the next command after the reply, on one disk; the runs differ by up to a third. If every client writes, B and C take about the same time for each command, and a difference there is one between runs.
- If a sync fails, the data may be gone although a later sync succeeds: stop answering writes.
- The command loop of C keeps asking for new commands while it waits for the disk, so it keeps a core busy.
