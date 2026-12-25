# Values alive at each block

Problem: Find out which values of a program are alive at the start of each block, by joining sets until nothing changes.

Search words: liveness, reaching definitions, dataflow, ssa, sparse

## Versions

- **A**: a set of bits with a place for every value, for each block
- **B** `pebble-041`: the same, with one summary bit for each word, so that only words in use are visited
- **C** `croaring-001`: chunks of 1,024 values: up to 32 members as sorted 16-bit numbers, more as bits
- **D** `v8-142`: a sorted list of chunks of 1,024 bits; a chunk is made when its first bit is set
- **E** `v8-142`: a sorted list of single words of 64 bits with their numbers

## Go straight to

- size: up to 600 blocks and 8,000 values; use: time: **A**. Gain over B 1.29-4.3x, C 3.4-6.8x, D 0.96-2.0x, E 0.93-2.5x.
- size: thousands of blocks and tens of thousands of values; rate: about 3 in 100 values used far away; use: time:
  - Compiled for plain x86-64: **E** (`v8-142`). Gain over A 1.16x, B 2.8x, C 6.8x, D 1.04x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 4.0x, C 8.4x, D 1.35x, E 1.24x.
- size: any; use: memory of all sets (fewest KB): **E** (`v8-142`). Gain over A 1.26-65x, B 1.44-66x, C 3.5-44x, D 2.1-4.8x.
- size: thousands of blocks and tens of thousands of values; rate: hardly any value used far away; use: time: **E** (`v8-142`). Gain over A 3.0-4.4x, B 8.8-10x, C 13x, D 1.19-1.20x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `place-of-a-present-row` if members must be counted in front of a place.
- See the path `values-needed-behind-a-block` if the sets are small and the order in which the blocks are visited is the question.
- See the path `variables-stored-on-every-path` if the question is what has surely been stored.
