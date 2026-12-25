# Decoded blocks in a small cache

Problem: Keep the recently decoded blocks of a texture in a small cache for single reads.

Search words: tag, bucket, movemask, texture cache

## Versions

- **A**: a hash map and an exact list of last use
- **B**: one slot for each hash value; a new block replaces the old one there
- **C** `zstd-016`: rows of 4 slots, keys compared one after the other, the slot to replace goes round
- **D** `zstd-016` + `tigerbeetle-085`: the same rows, the four keys compared with one vector instruction
- **E** `libdeflate-070`: rows of 4 slots; a new block goes to the front and the others move down by one
- **F** `abseil-081` + `tigerbeetle-085`: rows of 16 slots, one byte of the hash for each, compared at once; the slot to replace goes round
- **G** `embree-026`: the blocks fill a ring in segments; a table points into it, and a time stamp tells whether the entry still lives

## Go straight to

- order: line by line through neighbouring blocks: **B**. Gain over A 1.08-1.38x, C 1.07-1.15x, D 1.06-1.11x, E 1.06-1.08x, F 1.07-1.19x, G 1.06-1.13x.
- order: along slanted lines: **E** (`libdeflate-070`). Gain over A 1.02-1.22x, B 1.36-1.52x, C 1.01-1.08x, D 0.95-1.00x, F 1.00-1.05x, G 1.00-1.05x.
- order: jumping about in a few hot areas that hardly fit the cache: **A**. Gain over B 1.61-2.4x, C 1.28-1.65x, D 1.17-1.63x, E 1.28-1.65x, F 1.07-1.40x, G 1.96-2.8x. The misses decide here: rows of 4 lose blocks that are still needed.
- order: at random, nearly every read misses: **G** (`embree-026`). Gain over A 1.10-1.12x, B 0.99-1.02x, C 1.00-1.03x, D 1.00-1.03x, E 1.01-1.04x, F 1.01x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Count the misses of your own reads: if decoding is dear, a few more misses cost more than a slow lookup.
- A key value that never occurs marks an empty slot.
