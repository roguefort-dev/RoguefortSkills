# Membership filter probe

Problem: Test keys against a Bloom filter, which says "surely absent" or "perhaps present".

Search words: blocked, cache line, multiply-shift

## Versions

- **A**: the bits of a key lie anywhere in the filter; each place is a remainder of a division
- **B**: the same, but each place is taken from the upper half of a product
- **C** `pebble-084`: the hash chooses one line of 64 bytes, and all bits of the key lie in it
- **D** `tigerbeetle-067`: the hash chooses a block of 32 bytes; one bit is tested in each of its eight 32-bit words, in plain code
- **E** `tigerbeetle-067`: the same block; the eight bits are made and tested with one vector operation each. Needs AVX2.

## Go straight to

- size: filter fits the caches (up to about 200,000 keys): **E** (`tigerbeetle-067`). Gain over A 7.4-11x, B 3.7-7.3x, C 2.4-5.1x, D 1.04-3.9x.
  - On a processor without AVX2: **C** (`pebble-084`). Gain over A 1.72-3.7x, B 1.20-1.95x, D 0.75-1.55x. Slower than D in "200000 keys, 16 bits per key, 50% present" (compiled for plain x86-64).
- size: filter far larger than the caches: **E** (`tigerbeetle-067`). Gain over A 4.1-7.6x, B 3.7-6.7x, C 1.79-3.3x, D 1.06-2.6x.
  - On a processor without AVX2: **D** (`tigerbeetle-067`). Gain over A 1.72-3.0x, B 1.56-2.6x, C 0.72-1.31x. Slower than C in "60000000 keys, 16 bits per key, 1% present" (compiled for plain x86-64).
- Anything else: **D** (`tigerbeetle-067`), the best over all measured cases without special needs. Gain over A 1.72-10x.

## Notes

- See the path `filter-bits-per-level` if the question is how many bits each level of a store gets.
- See the path `filter-in-front-of-a-table` if the question is whether a filter pays at all.
- See the path `skip-runs-without-key` if a filter stands before each of several sorted runs.
- Each layout is a format of its own: a filter stored by one version cannot be read by another.
- Choose the number of bits for each key from measured shares of false hits; the formula for bits that lie anywhere is too hopeful for blocks.
- Not exactly the same result: within the share of absent keys that pass by mistake: a present key is never refused, but filters that keep the bits of a key close together let a few more absent keys pass at the same size.
