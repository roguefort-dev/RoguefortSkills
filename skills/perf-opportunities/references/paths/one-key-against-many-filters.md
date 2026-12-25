# One key against many filters

Problem: Many files have a Bloom filter each; ask for one key which files may hold it.

Search words: lsm, sst, one hash, fingerprint, bit-sliced

## Versions

- **A**: the key is hashed again for each probe, with another seed
- **B** `rocksdb-040`: one hash for each file; the probes follow by adding a step
- **C** `rocksdb-040` + `tigerbeetle-028`: one hash for all files, since all use the same function
- **D** `rocksdb-040` + `tigerbeetle-028` + `jemalloc-010`: one wide hash for all files; one half is the start, the other the step
- **E** `rocksdb-040` + `tigerbeetle-028` + `jemalloc-010`: the same, but a hash becomes a place by a wide product and not by a remainder
- **F** `tigerbeetle-067`: all probes of a file fall into one block of 32 bytes; one hash for each file
- **G** `tigerbeetle-067` + `tigerbeetle-028`: one block of 32 bytes for each file, and one hash and one mask for all files
- **H** `dpdk-010`: one table for all files: bit i of every filter lies in one word, the words of all probes are joined with "and", and the bits left name the files; the number of places is a power of two. Not if the filters cannot share one table, because their sizes differ or files come and go often. Takes more memory.
- **I** `dpdk-010`: the same, but it stops when no bit is left. Not if the filters cannot share one table, because their sizes differ or files come and go often. Takes more memory.
- **J** `dpdk-010`: as I, with 10 places for each key and a wide product instead of a mask. Not if the filters cannot share one table, because their sizes differ or files come and go often.
- **K** `dpdk-010`: as H, with 10 places for each key and a wide product instead of a mask. Not if the filters cannot share one table, because their sizes differ or files come and go often.

## Go straight to

- size: about 4 files: **G** (`tigerbeetle-067` + `tigerbeetle-028`). Gain over A 7.0-9.2x, B 5.3-7.1x, C 3.6-5.8x, D 3.6-5.9x, E 2.7-4.2x, F 1.78-4.2x, H 0.99-1.25x, I 1.29-1.73x, J 1.40-1.86x, K 1.12-1.40x.
- size: 20 to 60 files, some thousand keys in each: **H** (`dpdk-010`). Gain over A 28-118x, B 20-89x, C 12-66x, D 12-65x, E 8.1-43x, F 6.2-44x, G 1.66-5.5x, I 1.11-1.53x, J 1.18-1.64x, K 1.11-1.48x.
  - If the filters cannot share one table, because their sizes differ or files come and go often: **G** (`tigerbeetle-067` + `tigerbeetle-028`). Gain over A 14-28x, B 12-21x, C 7.2-13x, D 7.2-13x, E 4.9-8.4x, F 2.9-12x.
- size: about 20 files, some 100,000 keys in each: **K** (`dpdk-010`). Gain over A 12-22x, B 8.3-12x, C 5.0-6.6x, D 5.6-7.1x, E 4.3-5.4x, F 3.6-8.7x, G 1.09-1.51x, H 0.87-1.21x, I 0.97-1.26x, J 1.02-1.34x. Slower than H in "20 files of 200000 keys of 16 bytes" (compiled with AVX-512).
  - If the filters cannot share one table, because their sizes differ or files come and go often: **G** (`tigerbeetle-067` + `tigerbeetle-028`). Gain over A 11-15x, B 6.4-8.0x, C 3.3-5.5x, D 3.7-5.7x, E 2.9-4.5x, F 3.0-5.8x.
- Anything else: **G** (`tigerbeetle-067` + `tigerbeetle-028`), the best over all measured cases without special needs. Gain over A 7.0-28x.

## Notes

- See the path `id-in-one-of-many-packs` if the key must be found in the files, and joining their lists is possible.
- See the path `skip-runs-without-key` if the runs themselves are searched as well.
- B and C read the same filters. The other versions set other bits, so filters that are stored already must be written again.
- The blocks of F and G give somewhat more false hits for the same memory, the larger tables of H and I fewer.
- F and G need at least one block for each file, also for a file without keys.
- H to K hold 1, 2, 4, 8, 16, 32 or 64 bits for each place, so some stay empty if the number of files lies between, up to nearly half of the memory. More than 64 files need several words for each place.
- K instead of H saves the rounding up of the places to a power of two, which can take up to twice the memory.
- In H to K a file that goes must have its bit cleared in every place before another file can take it.
- Not exactly the same result: within the false hits: a file that holds the key is always named, others wrongly in about 1 of 100 cases or fewer.
