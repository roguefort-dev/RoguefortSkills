# Hash table nearly full

Problem: An open-addressing table that must be nearly full to save memory.

## Versions

- **A**: (bucket scheme) one bucket of slots for each key
- **B** `dragonfly-001`: (bucket scheme) one bucket and a shared stash
- **C**: (bucket scheme) two buckets, the first with room is taken
- **D** `dragonfly-002`: (bucket scheme) two buckets, the emptier one is taken
- **E** `dragonfly-002`: (bucket scheme) the emptier one, and an entry pushed aside if both are full
- **F** `dragonfly-001`: (bucket scheme) two buckets and a stash
- **G** `dragonfly-001` + `dragonfly-002`: (bucket scheme) the emptier one and a stash
- **H** `dragonfly-001` + `dragonfly-002` + `dragonfly-040`: (bucket scheme) emptier one, push aside, stash and hints
- **I**: linear probing, kept half empty
- **J**: linear probing, nearly full
- **K** `clickhouse-065`: linear probing in the order of the hash, nearly full
- **L** `abseil-081`: a tag for each slot, compared a group at a time
- **M** `rocksdb-015`: two groups of four slots for each key
- **N** `dragonfly-001` + `dragonfly-002` + `dragonfly-040`: segments with tags and hints
- **O**: segments without tags
- **P**: segments without hints
- **Q**: segments, time of splits included

## Go straight to

- look-ups that mostly hit, table fits the caches: **L** (`abseil-081`). Faster than I 1.05-2.3x, J 1.74-6.2x, K 2.5-7.9x, M 1.49-4.5x, N 1.7-4.2x, O 4.3-12x, P 1.66-4.1x.
- look-ups of any kind, table of a million keys or more: **L** (`abseil-081`). Faster than I 1.06-3.3x, J 2.2-22x, K 2.3-9.0x, M 0.88-3.9x, N 1.01-2.4x, O 4.5-14x, P 1.07-3.1x. Slower in some cases than M (most in "1824522 keys, 87%, half found", plain x86-64).
- many absent keys, table fits the caches and is 87% full: **N** (`dragonfly-001` + `dragonfly-002` + `dragonfly-040`). Faster than I 1.45-2.4x, J 4.1-5.8x, K 2.8-4.1x, L 1.76-2.9x, O 4.3-6.7x, P 1.15-1.32x. Two groups of four (M) are faster still in a build without AVX2.
- memory for growth in small steps: **H** (`dragonfly-001` + `dragonfly-002` + `dragonfly-040`). Better than A 1.82x, B 1.13x, C 1.43x, D 1.22x, E 1.18x, F 1.04x, G 1.01x.

## Notes

- The half-empty table (I) is the fastest to fill and for hits in tables far larger than the caches; it takes 1.7 to 2x the memory.
