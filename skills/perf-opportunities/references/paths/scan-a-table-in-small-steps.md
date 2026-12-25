# Scan a table in small steps

Problem: Hand out all keys of a hash table in small steps, while the table may change and grow between the steps.

Search words: reverse binary, cursor, rehash, redis

## Versions

- **A**: the first step copies all keys, and the next steps read the copy. Not if the program cannot hold a copy of all keys for each open scan, or cannot stop to make it.
- **B** `redis-014`: the caller keeps a cursor: the bucket number, counted up from its highest bit
- **C** `dragonfly-005`: the bucket is the high bits of the hash, and the cursor is a place in the space of all hashes that only goes up. Not if the bucket must come from the low bits of the hash.

## Go straight to

- size: up to a hundred thousand keys: **A**. Gain over B 1.33-1.79x, C 0.95-1.01x.
  - If the program cannot hold a copy of all keys for each open scan, or cannot stop to make it: **C** (`dragonfly-005`). Gain over B 1.34-1.79x.
    - If the bucket must come from the low bits of the hash: **B** (`redis-014`).
- size: millions of keys: **A**. Gain over B 1.75-4.7x, C 0.86-1.15x. Slower than C in "8388608 keys, packed buckets" (compiled for plain x86-64).
  - If the program cannot hold a copy of all keys for each open scan, or cannot stop to make it: **C** (`dragonfly-005`). Gain over B 1.53-5.5x.
    - If the bucket must come from the low bits of the hash: **B** (`redis-014`).
- Anything else: **B** (`redis-014`), the best over all measured cases without special needs. Gain over A 0.21-0.75x. Slower than A in "8388608 keys, packed buckets" (compiled for plain x86-64).

## Notes

- See the path `key-already-passed-by-a-scan` to tell whether a key was already handed out.
- B and C are there for what they do not need: no memory for each scan, and no pause at the first step. The length of this pause was not timed.
- The cursor of B jumps through the table, which costs a wait for memory for nearly each bucket when the table is large.
- Without a change of the size each key comes once in all versions. A key that is in the table all the time is never lost.
- Limit the empty buckets that one step may pass, or a step in a nearly empty table takes long.
- In C a table with a single bucket would shift by the whole width of the hash: treat it apart.
- Not exactly the same result: within keys that come twice if the table changes its size in B and C; A gives the keys of one moment, also those that were deleted since.
