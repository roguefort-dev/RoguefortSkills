# Hash of a large buffer

Problem: Compute a 64-bit hash of a buffer.

Search words: xxhash, wyhash, multiply, mum, fold

## Versions

- **A**: one multiplication for each byte
- **B** `netty-088`: one multiplication for each word of 8 bytes
- **C** `abseil-061`: 8 bytes at a time, multiplied to double width, both halves joined
- **D** `redis-116` + `netty-088`: words go in turn to four independent hashes, which are joined at the end
- **E** `redis-116` + `abseil-061`: four independent hashes with the double-width product

## Go straight to

- size: 100 bytes or more: **D** (`redis-116` + `netty-088`). Gain over A 8.7-26x, B 1.09-4.8x, C 1.16-4.8x, E 0.95-1.70x.

## Notes

- See the path `hash-of-bytes-on-a-64-bit-machine` if the hash works in rounds already, but on 32 bits at a time.
- Stored hashes become useless when the function changes. None of these protects against someone who wants a collision.
- Not exactly the same result: within the value of the hash: each version gives other values; A, B and D notice every single changed bit, C and E miss one with a tiny chance.
