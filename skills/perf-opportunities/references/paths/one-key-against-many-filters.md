# One key against many filters

Problem: Many files have a Bloom filter each; ask for one key which files may hold it.

Search words: lsm, sst, one hash, fingerprint

## Versions

- **A**: the key is hashed again for each probe, with another seed
- **B** `rocksdb-040`: one hash for each file; the probes follow by adding a step
- **C** `rocksdb-040` + `tigerbeetle-028`: one hash for all files, since all use the same function
- **D** `rocksdb-040` + `tigerbeetle-028` + `jemalloc-010`: one wide hash for all files; one half is the start, the other the step
- **E** `rocksdb-040` + `tigerbeetle-028` + `jemalloc-010`: the same, but a hash becomes a place by a wide product and not by a remainder
- **F** `tigerbeetle-067`: all probes of a file fall into one block of 32 bytes; one hash for each file
- **G** `tigerbeetle-067` + `tigerbeetle-028`: one block of 32 bytes for each file, and one hash and one mask for all files

## Go straight to

- size: any: **G** (`tigerbeetle-067` + `tigerbeetle-028`). Gain over A 6.9-28x, B 5.3-21x, C 3.6-13x, D 3.5-13x, E 2.7-8.3x, F 1.78-12x.

## Notes

- See the path `id-in-one-of-many-packs` if the key must be found in the files, and joining their lists is possible.
- See the path `skip-runs-without-key` if the runs themselves are searched as well.
- B and C read the same filters. The other versions set other bits, so filters that are stored already must be written again.
- Blocks give somewhat more false hits for the same memory.
- F and G need at least one block for each file, also for a file without keys.
- Not exactly the same result: within the false hits: a file that holds the key is always named, others wrongly in about 1 of 100 cases.
