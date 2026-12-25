# Is each id in a small set

Problem: Tell for each id of a sequence whether it is in the small sorted set of the current rule.

Search words: bloom

## Versions

- **A**: a search by halves in the sorted list
- **B** `mgba-197`: three words of 64 bits, each indexed by other bits of the id, reject most ids; the list answers the rest
- **C** `mgba-197`: the same with four words
- **D** `tigerbeetle-019`: ids below the smallest or above the largest member are rejected, then the list
- **E** `sqlite-033`: a Bloom filter with about 10 bits for each member and two bits in one word, then the list
- **F** `mesen2-025`: one bit for each 64 ids, then a hash table of the members
- **G** `duckdb-001`: 512 bits that begin at the first member, if all members fit in there, else the list
- **H** `nats-011`: pages of 512 bits, found by a search in the sorted page numbers
- **I** `nats-011` + `melonds-010`: the same pages, the last one is tried first
- **J** `ares-071`: a hash table from the number of a 64-bit word to the word
- **K** `dolphin-286`: one bit for each possible id. Not if the ids have no small upper bound, or there are too many sets for one bit for each possible id.

## Go straight to

- shape: about 20 members within 150 ids of each other: **G** (`duckdb-001`). Gain over A 3.5-14x, B 2.0-5.0x, C 2.7-12x, D 1.63-6.0x, E 1.62-5.1x, F 1.56-2.0x, H 1.80-9.9x, I 1.92-9.8x, J 4.7-18x, K 0.72-1.93x. Slower than K in "20 members within 150 ids, 70 distinct ids, 12 in all, ns per id" (compiled for plain x86-64).
- shape: about 100 members, scattered or in short runs: **K** (`dolphin-286`). Gain over A 6.3-41x, B 4.1-30x, C 7.1-32x, D 5.1-43x, E 2.5-4.4x, F 1.13-4.3x, G 6.1-42x, H 4.5-44x, I 4.4-42x, J 7.8-13x.
  - If the ids have no small upper bound, or there are too many sets for one bit for each possible id: **F** (`mesen2-025`). Gain over A 2.1-17x, B 1.31-7.9x, C 2.1-8.5x, D 1.48-16x, E 0.71-2.7x, G 2.1-16x, H 1.96-16x, I 1.48-15x, J 2.3-11x. Slower than E in "100 scattered members, 70 distinct ids, ns per id" (compiled for plain x86-64).
- shape: thousands of scattered members: **K** (`dolphin-286`). Gain over A 18-48x, B 19-48x, C 20-49x, D 19-50x, E 3.1-5.4x, F 7.3-8.1x, G 18-49x, H 6.2-27x, I 3.6-26x, J 2.0-2.3x.
  - If the ids have no small upper bound, or there are too many sets for one bit for each possible id: **J** (`ares-071`). Gain over A 8.9-21x, B 9.0-21x, C 9.6-21x, D 9.0-21x, E 1.51-2.4x, F 3.4-3.7x, G 8.9-21x, H 3.1-12x, I 1.81-11x.
- shape: about 3 members:
  - Compiled for plain x86-64: **K** (`dolphin-286`). Gain over A 2.3-11x, B 1.50-1.52x, C 1.54-1.66x, D 0.66-9.2x, E 1.93-2.3x, F 1.05-1.34x, G 2.5-11x, H 2.4-12x, I 2.7-12x, J 7.5-13x. Slower than D in "3 members, 70 distinct ids, ns per id" (compiled for plain x86-64).
    - If the ids have no small upper bound, or there are too many sets for one bit for each possible id: **F** (`mesen2-025`). Gain over A 1.75-9.9x, B 1.14-1.44x, C 1.25-1.51x, D 0.63-8.3x, E 1.44-2.1x, G 1.84-10x, H 1.77-11x, I 2.0-11x, J 5.6-12x. Slower than D in "3 members, 70 distinct ids, ns per id" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **F** (`mesen2-025`). Gain over A 1.80-11x, B 1.13-1.51x, C 1.27-1.70x, D 0.63-8.8x, E 1.47-2.0x, G 1.45-10x, H 1.77-12x, I 1.83-12x, J 5.7-12x, K 0.79-1.02x. Slower than D in "3 members, 70 distinct ids, 12 in all, ns per id" (compiled with AVX-512), K in "3 members, 70 distinct ids, 12 in all, ns per id" (compiled with AVX-512).
- use: memory counts; size: up to about 100 members (fewest bytes per set): **A**. Gain over B 1.06-3.0x, C 1.08-3.7x, D 1.02-1.67x, E 1.32-2.3x, F 2.9-13x, G 0.90-6.7x, H 1.10-18x, I 1.10-18x, J 1.19-11x, K 19-625x. Slower than G in "20 members within 150 ids, size" (compiled for plain x86-64).
- use: memory counts; size: thousands of members (fewest bytes per set): **K** (`dolphin-286`). Gain over A 1.56x, B 1.56x, C 1.56x, D 1.56x, E 2.1x, F 4.4x, G 1.57x, H 1.13x, I 1.13x, J 4.4x.
  - If the ids have no small upper bound, or there are too many sets for one bit for each possible id: **H** (`nats-011`). Gain over A 1.38x, B 1.38x, C 1.38x, D 1.38x, E 1.86x, F 3.9x, G 1.39x, I 1.00x, J 3.9x.
- Anything else: **F** (`mesen2-025`), the best over all measured cases without special needs. Gain over A 1.75-17x.

## Notes

- See the path `numbers-that-occur-in-a-second-list` if the set is new for each long list, so that the time to make its table counts.
- See the path `ranges-and-rising-ids-into-a-paged-set` if the question is how to fill such a set.
- F marks an empty slot with the largest number of 32 bits, so this number cannot be a member there.
- D, G and I need a set with at least one member.
- I writes the place of the last page at each change of page, so each thread needs a place of its own.
