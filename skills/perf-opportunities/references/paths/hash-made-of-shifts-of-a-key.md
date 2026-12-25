# Hash made of shifts of a key

Problem: Compute the hash that network cards use to choose a queue: for every set bit of the input, 32 bits of a key, beginning at that bit, are joined by exclusive or.

Search words: toeplitz, rss, receive side scaling, xor

## Versions

- **A**: a test for each bit of the input
- **B**: no test: each bit is made into a mask for its part of the key
- **C** `dolphin-173`: only the set bits are visited, each found with a bit scan
- **D** `redis-111`: a table for each half byte of the input (128 bytes for each byte of it), the results are joined
- **E** `redis-111`: a table for each byte of the input (1 KB for each byte of it), the results are joined

## Go straight to

- size: any (12 to 36 bytes): **E** (`redis-111`). Gain over A 36-73x, B 5.3-17x, C 6.6-15x, D 1.97-2.5x.

## Notes

- See the path `port-changed-until-a-hash-fits` if an input with a wanted hash is searched.
- The key must be at least 4 bytes longer than the input.
- The tables belong to one key: make them again when the key changes. They take 12 to 36 KB in E and 1.5 to 4.5 KB in D; where the first cache is needed for other data, D is the safer choice.
- The time of A and C depends on the input, and the tables show through the cache what was asked. This hash is no protection for secrets anyway.
