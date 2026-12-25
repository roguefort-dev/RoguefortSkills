# Limit distinct keys

Problem: Let at most a given number of different keys pass in a period.

Search words: rate limit, cardinality, bloom

## Versions

- **A**: a set with a copy of each key that has passed
- **B**: a set of the 64-bit hashes of the keys. Not if two keys with the same 64-bit hash may not count as one.
- **C** `folly-080`: all keys in one buffer; the hash table holds short numbers and a part of the hash
- **D** `victoriametrics-110`: 16 bits for each allowed key; four places from one hash are tested and set. Not exact. Not if two keys with the same 64-bit hash may not count as one.
- **E** `victoriametrics-110`: the same with a hash of its own for each of the four places. Not exact. Not if two keys with the same 64-bit hash may not count as one.
- **F** `mgba-197`: two bits in front of the set answer for most keys that are not in it

## Go straight to

- use: time counts: **B**. Gain over A 1.25-2.1x, C 1.35-1.99x, D 1.03-1.11x, E 1.25-1.71x, F 1.30-2.7x.
  - If two keys with the same 64-bit hash may not count as one: **A**. Gain over C 0.84-1.18x, F 1.04-1.30x. Slower than C in "limit 200000, 1000000 distinct keys" (compiled with AVX-512).
- use: memory counts (fewest KB): **D** (`victoriametrics-110`). Gain over A 26-59x, B 2.9-9.2x, C 27-48x, E 1.00x, F 27-59x.
  - If the result must be exact: **B**. Gain over A 6.3-8.9x, C 4.9-9.9x, F 6.4-9.1x.
    - If two keys with the same 64-bit hash may not count as one: **C** (`folly-080`). Gain over A 0.90-1.29x, F 0.92-1.30x. Slower than A in "limit 200000, 100000 distinct keys, memory" (compiled for plain x86-64).

## Notes

- D and E let a few more keys pass than allowed, but never refuse a key that has passed before.
- With hashes instead of keys, a stranger who knows the seed can make keys that count as one.
