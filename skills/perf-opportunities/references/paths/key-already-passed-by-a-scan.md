# Key already passed by a scan

Problem: Tell whether a changed key was already handed out by a walk over a hash table that goes on in small steps.

Search words: cursor, snapshot, bit reversal

## Versions

- **A**: a hash set of all keys handed out so far
- **B**: one bit for each key, set when the key is handed out. Not if the keys have no small numbers.
- **C** `valkey-005` + `redis-014`: the walk goes through the buckets in the order of their reversed bits; the reversed bucket number is compared with the reversed cursor
- **D** `dragonfly-005`: the bucket is the high bits of the hash and the walk goes upwards; the bucket number is compared with the cursor. Not if the bucket must come from the low bits of the hash.

## Go straight to

- size: thousands of keys: **D** (`dragonfly-005`). Gain over A 3.7-9.9x, B 1.09-1.77x, C 1.17-1.66x.
  - If the bucket must come from the low bits of the hash:
    - Compiled for plain x86-64: **B**. Gain over A 3.4-4.3x, C 0.95-1.43x.
      - If the keys have no small numbers: **C** (`valkey-005` + `redis-014`). Gain over A 2.4-4.6x.
    - Compiled with AVX-512 allowed: **C** (`valkey-005` + `redis-014`). Gain over A 3.7-7.7x, B 0.99-1.37x.
- size: hundreds of thousands of keys: **D** (`dragonfly-005`). Gain over A 2.9-4.3x, B 0.77-1.35x, C 0.89-1.88x. Slower than B in "262144 buckets, 8 questions a step" (compiled with AVX-512), C in "262144 buckets, 8 questions a step" (compiled with AVX-512).
  - If the bucket must come from the low bits of the hash: **B**. Gain over A 2.2-4.3x, C 1.01-1.70x.
    - If the keys have no small numbers: **C** (`valkey-005` + `redis-014`). Gain over A 1.72-4.3x.
- Anything else: **C** (`valkey-005` + `redis-014`), the best over all measured cases without special needs. Gain over A 1.72-7.7x.

## Notes

- See the path `scan-a-table-in-small-steps` for the scan itself.
- A and B need memory that grows with the number of keys, C and D none.
- When the table doubles, the cursor must be doubled too.
- The table must not shrink during the walk: a bucket can then hold keys from both sides of the cursor.
- C and D tell whether the bucket of a key was passed. A key that was inserted there later counts as handed out, though the walk never gave it; A and B say no for it.
