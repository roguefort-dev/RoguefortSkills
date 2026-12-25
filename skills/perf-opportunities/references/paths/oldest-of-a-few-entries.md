# Oldest of a few entries

Problem: A small group of 4, 8 or 16 entries, such as a set of a cache, notes each use; when one has to go, find the entry that was used longest ago.

Search words: lru, eviction, associative, recency, permutation

## Versions

- **A**: each entry keeps the time of its last use; all times are compared
- **B** `pcsx2-016`: a list of bytes with the entries in the order of use; the used one moves to the front
- **C**: a list with links in both directions
- **D** `dpdk-068`: the numbers of the entries in the order of use, 4 bits each in one word; the place of the used one is found with a sum over all fields
- **E** `dpdk-068`: the same word; the place is found at once: XOR with the number in all fields, then subtract 1 from each field and look for the one that was zero
- **F**: a square of bits: a use sets row i and clears column i; the oldest entry has an empty row

## Go straight to

- size: 4 entries; use: the oldest is asked for after nearly every use: **F**. Gain over A 1.33-3.9x, B 2.8-3.6x, C 2.3-3.3x, D 1.44-1.87x, E 1.20-1.64x.
- size: 4 entries; use: the oldest is asked for seldom, about once in ten uses: **A**. Gain over B 3.1-4.9x, C 2.9-3.7x, D 1.45-2.2x, E 1.25-1.94x, F 0.80-1.35x. Slower than F in "4 entries, 65,536 groups, asked one time in ten" (compiled with AVX-512).
- size: 8 entries: **F**. Gain over A 1.14-5.3x, B 3.7-7.3x, C 2.8-3.6x, D 2.3-6.6x, E 1.23-2.9x.
- size: 16 entries; use: the oldest is asked for after nearly every use: **E** (`dpdk-068`). Gain over A 2.2-6.2x, B 2.8-3.7x, C 1.08-2.0x, D 1.71-4.7x, F 2.4-3.4x.
- size: 16 entries; use: the oldest is asked for seldom, about once in ten uses: **A**. Gain over B 3.1-5.9x, C 1.97-2.3x, D 1.57-5.8x, E 0.92-1.77x, F 2.5-4.2x.
- Anything else: **E** (`dpdk-068`), the best over all measured cases without special needs. Gain over A 0.51-6.2x. Slower than A in "8 entries, one group, asked one time in ten" (compiled with AVX-512).

## Notes

- See the path `oldest-unused-cache-entry` if the cache is one large list and entries can be in use.
- See the path `results-kept-over-many-rounds` if the worth of an entry counts more than its last use.
- Bytes for a group of 4, 8 and 16 entries: A 16, 32 and 64; B 4, 8 and 16; C 10, 18 and 34; D and E 8 each; F 2, 8 and 32.
- The times of A have 32 bits and are wrong when the counter wraps, after 4 billion uses. The other versions have no counter.
- Several threads: A writes one word for a use but needs a time that all threads share; the others change the whole order and need a lock or an exchange.
- B and E are adapted: `pcsx2-016` only searches in the order of the last use, and `dpdk-068` keeps four numbers of 16 bits and has no such subtraction.
- D and E hold at most 16 entries in a word of 64 bits.
