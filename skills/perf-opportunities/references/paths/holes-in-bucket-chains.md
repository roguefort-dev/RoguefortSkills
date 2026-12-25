# Holes in bucket chains

Problem: Delete, insert and look up keys in a hash table whose buckets hold 7 keys and are chained when they are full.

Search words: tombstone, compact

## Versions

- **A**: a deleted key leaves a mark; the table is built anew when a third of the entries are marks. Not if an entry must keep its place, or a walk over the table goes on while it changes.
- **B**: a free place is used again by the next insert in the chain; the chain never gets shorter
- **C** `valkey-001`: the last entry of the chain is moved into the hole, and an empty bucket leaves the chain. Not if an entry must keep its place, or a walk over the table goes on while it changes.

## Go straight to

- use: keys deleted and inserted: **B**. Gain over A 1.67-6.8x, C 0.93-1.40x.
- use: lookups of keys that exist: **C** (`valkey-001`). Gain over A 1.02-1.98x, B 0.85-1.46x. Slower than B in "500000 keys, 1.9 per bucket, lookup, found" (compiled with AVX-512).
  - If an entry must keep its place, or a walk over the table goes on while it changes: **B**.
- use: lookups of keys that do not exist: **C** (`valkey-001`). Gain over A 0.92-1.62x, B 0.84-1.73x. Slower than B in "500000 keys, 1.9 per bucket, lookup, absent" (compiled with AVX-512).
  - If an entry must keep its place, or a walk over the table goes on while it changes: **B**.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.61-6.8x. Slower than A in "5000 keys, 2.4 per bucket, lookup, absent" (compiled with AVX-512).

## Notes

- See the path `hash-table-churn-deletions` for a table without chains.
- B keeps long chains after many keys were deleted at once. C gives their buckets back.
