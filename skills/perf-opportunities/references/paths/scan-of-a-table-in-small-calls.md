# Scan of a table in small calls

Problem: Visit a hash table one bucket for each call; the caller keeps a cursor and works between two calls.

Search words: incremental

## Versions

- **A** `redis-014`: the cursor counts in reversed bit order; a call visits the entries of its bucket and returns the next cursor
- **B** `redis-014` + `valkey-051`: the next cursor is worked out first, and its bucket is requested; then the entries are visited. Not if callers often stop after one call.
- **C** `redis-014` + `valkey-051`: as B, and the entries of the present bucket are requested too. Not if callers often stop after one call.

## Go straight to

- size: up to 200,000 entries: **A** (`redis-014`). Gain over B 0.90-1.00x, C 0.93-1.10x. Slower than B in "7000 entries, a call per bucket, 0 ns between" (compiled with AVX-512).
- size: 2 million entries: **B** (`redis-014` + `valkey-051`). Gain over A 1.02-1.35x, C 0.98-1.28x.
  - If callers often stop after one call: **A** (`redis-014`).
- Anything else: **A** (`redis-014`), the best over all measured cases without special needs.

## Notes

- See the path `walk-a-table-of-cache-line-buckets` if one call visits the whole table.
- B gains more if the caller works between the calls: 1.18 to 1.44 times with 100 ns between them, 1.02 to 1.24 times without.
- C was slower than B without work between the calls and equal to it with 100 ns.
