# Last matching rows stored as differences

Problem: Find the last few rows that pass a test, in a column that stores each value as the difference to the one before.

Search words: delta, checkpoint, scan

## Versions

- **A**: a walk from the front adds the differences and keeps the newest matches in a ring
- **B** `questdb-027`: blocks of rows from the end; each block is added up from its start value and stops the walk when enough rows have passed

## Go straight to

- size: any: **B** (`questdb-027`). Gain over A 1.19-9824x.

## Notes

- See the path `last-matching-rows` if each row can be read by itself.
- Each block needs its start value.
