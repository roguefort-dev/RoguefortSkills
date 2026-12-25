# Index of blocks of keys

Problem: Find a key in a sorted dictionary that stays in memory, or walk over all of its keys.

Search words: trie, front coding, b-tree

## Versions

- **A**: every key is a text of its own; a search by halves over all of them
- **B**: all keys behind each other in one buffer, with a list of their places
- **C** `rocksdb-059` + `rocksdb-060`: blocks of 32 keys, each stored as the number of bytes that it shares with the key before and the rest; an index of the shortest texts that part two blocks (measured for the size; F and G search in this form)
- **D** `pebble-036` + `rocksdb-060`: blocks with one common prefix, the rest of each key at a known place, so a block is also searched by halves; the same index
- **E** `lucene-105`: blocks of keys with a common prefix; a hash map from the prefix to its block, asked with shorter and shorter prefixes
- **F** `rocksdb-059` + `rocksdb-060`: the form of C; each key of the block is rebuilt and compared
- **G** `rocksdb-059` + `rocksdb-060` + `tantivy-015`: the form of C; no key is rebuilt, only the number of bytes that match so far is kept
- **H** `rocksdb-059`: all keys as differences in one buffer, read from front to back

## Go straight to

- use: searches; size: about 3,000 keys: **E** (`lucene-105`). Gain over A 0.93-1.54x, B 0.83-1.48x, D 0.81-1.57x, F 1.56-3.0x, G 0.71-1.23x. Slower than B in "3000 paths, ns per search" (compiled with AVX-512), D in "3000 paths, ns per search" (compiled with AVX-512), G in "3000 paths, ns per search" (compiled with AVX-512).
- use: searches; size: hundreds of thousands of keys; shape: short words: **E** (`lucene-105`). Gain over A 3.2-3.3x, B 2.2-2.4x, D 1.90-1.95x, F 2.6-2.7x, G 1.55-1.59x.
- use: searches; size: hundreds of thousands of keys; shape: long keys that begin alike, such as paths: **G** (`rocksdb-059` + `rocksdb-060` + `tantivy-015`). Gain over A 3.4-3.5x, B 1.57x, D 1.29x, E 1.20-1.25x, F 1.38-1.40x.
- use: walks over all keys: **B**. Gain over A 1.00-6.9x, H 3.0-7.9x.
- use: memory counts (fewest bytes per key): **C** (`rocksdb-059` + `rocksdb-060`). Gain over A 3.4-6.5x, B 1.61-2.2x, D 1.20-1.44x, E 1.33-1.75x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-6.9x.

## Notes

- E answers only whether an exact key is there. It cannot name the next larger key, the others can be changed to do that.
- The lengths take one byte here, so keys above 255 bytes need a wider field.
