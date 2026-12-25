# Expired rows in a cache

Problem: A cache holds rows read from a disk; some of the rows have expired but are still on the disk.

Search words: ttl, stale, invalidation, eviction

## Versions

- **A**: every row that is read goes into the cache
- **B** `scylladb-036`: expired rows are left out of the cache
- **C** `scylladb-036`: the same, and the cache remembers that nothing alive lies between two rows
- **D** `nginx-074`: a row goes into the cache at its second use
- **E** `duckstation-203`: expired rows go in, and are dropped when a range meets them there

## Go straight to

- use: requests to the disk; hits: no row has expired (fewest requests): **D** (`nginx-074`). Gain over A 1.00-1.03x, B 1.00-1.03x, C 1.00-1.03x, E 1.00-1.03x.
- use: requests to the disk, ranges and single reads; hits: 10% or more have expired (fewest requests): **C** (`scylladb-036`). Gain over A 1.01-8.1x, B 1.07-11x, D 1.01-7.9x, E 1.04-9.0x.
- use: requests to the disk, single reads that also ask for expired rows; hits: up to half have expired (fewest requests): **C** (`scylladb-036`). Gain over A 1.03-1.05x, B 1.07-1.15x, D 0.99-1.01x, E 1.03-1.05x.
- use: requests to the disk, single reads that also ask for expired rows; hits: most have expired (fewest requests): **C** (`scylladb-036`). Gain over A 1.23x, B 1.02x, D 1.08x, E 1.23x.

## Notes

- Counted, not timed.
- A range that is short of an expired row in B goes to the disk again each time, because the cache cannot know that the row is dead.
- In C the mark for a gap must go when a new row is written into it.
- All versions have the memory of 5,000 rows; the bound of a gap or a key without its row counts as a fifth of a row.
