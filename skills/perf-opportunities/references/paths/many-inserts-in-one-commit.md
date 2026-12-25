# Many inserts in one commit

Problem: Make many small inserts durable, each of which also changes a running total.

Search words: transaction, group commit, trigger, fsync

## Versions

- **A**: a commit with a sync for each insert, the total written each time
- **B** `sqlite-171`: 10 inserts in one commit, the total written once in it. Not if each insert must be safe before the next one is made.
- **C** `sqlite-171`: 1,000 inserts in one commit, the total written once at its end. Not if each insert must be safe before the next one is made.

## Go straight to

- size: any: **C** (`sqlite-171`). Gain over A 411-579x, B 42-58x.
  - If each insert must be safe before the next one is made: **A**.

## Notes

- See the path `commit-several-parts` for the syncs within one commit.
- An insert must not be reported as done before its commit is. A crash loses all inserts of the open commit.
- Not exactly the same result: within the moment at which an insert is safe: with several in one commit, only when that commit is done.
