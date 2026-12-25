# Property of a character

Problem: Look up a small property (a value of 4 bits) of a 21-bit character code; the characters that have one lie in 12 to 150 blocks.

Search words: unicode, two-stage table, trie

## Versions

- **A**: the blocks are compared one after the other
- **B**: a binary search over the blocks
- **C** `tigerbeetle-019`: the code is compared with the first and the last block, then the binary search
- **D** `flycast-109`: a table by the upper bits of the code tells which blocks touch this page of 4,096 codes; these are compared one after the other
- **E** `jemalloc-006`: 256 entries by the lower bits of the code hold the last answers; a miss does the binary search. Not if each thread cannot have a small table of its own that is written during look-ups.
- **F**: four levels of tables with shared parts, two values in a byte
- **G**: three levels of tables with shared parts, two values in a byte
- **H** `harfbuzz-081`: two levels: the upper bits give the number of a block of 128 bytes, and equal blocks are stored once
- **I** `harfbuzz-081` + `duckstation-099`: two levels, but the first one holds the start of the block minus the first code of its range, so that the whole code is added
- **J** `duckdb-001`: one byte for each possible code. Takes more memory.

## Go straight to

- hits: ASCII, or one script: **J** (`duckdb-001`). Gain over A 9.9-124x, B 4.6-24x, C 4.2-18x, D 5.1-17x, E 1.00-1.56x, F 3.4-5.0x, G 3.0-4.0x, H 1.29-1.98x, I 1.07-1.70x.
  - If memory is tight: **I** (`harfbuzz-081` + `duckstation-099`). Gain over A 8.6-75x, B 4.1-15x, C 3.9-10x, D 4.5-11x, E 0.89-0.94x, F 2.9-3.2x, G 2.3-2.8x, H 1.15-1.21x. Slower than E in "12 blocks, one script, ns per character" (compiled for plain x86-64).
- hits: characters of many scripts, or any character: **J** (`duckdb-001`). Gain over A 10-131x, B 6.2-20x, C 3.3-19x, D 2.4-13x, E 7.8-23x, F 2.8-4.9x, G 2.2-3.9x, H 1.11-1.98x, I 1.01-1.71x.
  - If memory is tight: **I** (`harfbuzz-081` + `duckstation-099`). Gain over A 8.7-125x, B 5.9-14x, C 3.2-11x, D 2.3-8.0x, E 7.4-15x, F 2.6-3.1x, G 2.1-2.6x, H 1.06-1.19x.
- Anything else: **I** (`harfbuzz-081` + `duckstation-099`), the best over all measured cases without special needs. Gain over A 8.6-125x.

## Notes

- See the path `loads-repeated-in-straight-code` if the keys are facts that come and go while you read.
- See the path `scattered-cases` if the numbers are not characters.
- See the path `sparse-table-of-states` if the table has two indices, such as state and character.
- With 12 blocks the list of blocks is the smallest form, then the four levels; with 150 blocks the three levels are the smallest. J has more than a megabyte, all others stay below a hundred KB.
- The tables lay in the cache. In a program with much other data J can lose, because each script touches lines of its own.
- The tables are made when the program is built; that was not timed. F to J need a test that the code is below 0x110000.
- Each look-up was made alone; the compiler was kept from turning the loop into vectors.
