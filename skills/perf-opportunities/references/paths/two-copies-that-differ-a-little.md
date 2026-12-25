# Two copies that differ a little

Problem: Bring two copies of a table to the same state: find the rows that are missing on one side and send them.

Search words: set reconciliation, merkle tree, checksum, sync, replication

## Versions

- **A**: one digest for each range of 10,000 rows; if it differs, both sides send all rows of the range
- **B**: one digest for each range of 100 rows; if it differs, both sides send all rows of the range
- **C** `scylladb-105`: one digest for each range of 10,000 rows; if it differs, one side sends a hash of each row, and only the missing rows follow
- **D** `scylladb-105`: the same with ranges of 100 rows
- **E** `h2o-011`: each side sends one coded set of the hashes of all its rows, with one wrong answer in 2^40; the other side sends what is not in it

## Go straight to

- hits: between 1 in 100,000 and half of the rows are missing on one side (fewest bytes sent): **D** (`scylladb-105`). Gain over A 2.3-1854x, B 1.06-98x, C 0.52-8.4x, E 0.99-63x. Slower than C in "rows of 50 bytes, 0.001% differ in groups".
- hits: every row is missing on one side (fewest bytes sent): **A**. Gain over B 1.00x, C 1.01-1.16x, D 1.01-1.16x, E 1.00-1.10x.

## Notes

- Nothing was timed: this is a count of the bytes that are sent, for 1,000,000 rows of 50 or 1,000 bytes, missing alone or in groups of 100.
- If nothing differs, only the digests are sent, 16 bytes for each range. Large ranges are cheaper then; E sends the hashes of all rows even in this case.
- Every version reads all rows once to make its digests or hashes. A and B read the rows of a differing range again to send them: up to twice as many bytes from the disk.
- A coded set with one wrong answer in 2^10 is smaller, but rows stayed missing: up to 476 of 1,000,000. Take it only if a later round with other hashes repairs the rest.
- Not exactly the same result: within the chance that two hashes of 64 bits are equal by accident.
