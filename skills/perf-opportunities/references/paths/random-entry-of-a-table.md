# Random entry of a table

Problem: Pick a random bucket of a table and a random entry in it.

Search words: rng, xorshift, multiply-shift, eviction, sampling

## Versions

- **A**: two numbers from a strong generator, each cut to size with a division
- **B**: two strong numbers, each cut to size with a product
- **C** `fnl-012`: one strong number, its two halves used for bucket and entry
- **D** `haproxy-132`: two numbers from a fast generator of the thread, with divisions. Not if nobody may be able to guess the picks.
- **E** `haproxy-132`: two fast numbers, with products. Not if nobody may be able to guess the picks.
- **F** `haproxy-132` + `fnl-012`: one fast number cut in two, with products. Not if nobody may be able to guess the picks.
- **G** `folly-012` + `fnl-012`: a counter is hashed, and the hash is cut in two. Not if nobody may be able to guess the picks.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **F** (`haproxy-132` + `fnl-012`). Gain over A 4.7-30x, B 4.7-29x, C 2.5-15x, D 1.46-2.9x, E 1.25-1.73x, G 1.00-1.25x.
    - If nobody may be able to guess the picks: **C** (`fnl-012`). Gain over A 1.89-2.0x, B 1.87-1.94x.
  - Compiled with AVX-512 allowed: **G** (`folly-012` + `fnl-012`). Gain over A 8.6-40x, B 8.4-38x, C 4.7-20x, D 2.0-3.9x, E 1.72-2.1x, F 1.44-1.55x.
    - If nobody may be able to guess the picks: **C** (`fnl-012`). Gain over A 1.81-2.0x, B 1.77-1.90x.

## Notes

- See the path `random-numbers-for-several-threads` if several threads draw from one generator.
- A bucket without entries must be sorted out first. A number cut in two (C, F, G) needs far fewer than 2^32 buckets.
- Not exactly the same result: within which entry is picked: all versions spread evenly over buckets and entries.
