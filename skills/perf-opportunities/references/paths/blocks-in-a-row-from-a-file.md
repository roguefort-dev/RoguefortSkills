# Blocks in a row from a file

Problem: Read blocks of a file that lie one after the other.

Search words: sequential read, read-ahead, pread

## Versions

- **A**: a request to the disk for each block
- **B**: requests of 32 KB into a buffer from which the blocks are taken
- **C**: requests of 128 KB into a buffer
- **D** `rocksdb-143`: requests of 128 KB, cut off at the end of the range. Not if the end of the wanted range is not known.
- **E** `rocksdb-143`: requests of 1 MB, cut off at the end of the range. Not if the end of the wanted range is not known.
- **F** `rocksdb-141`: requests that double from 16 to 256 KB while the reads go on in order
- **G** `rocksdb-141` + `rocksdb-143`: the same, cut off at the end of the range. Not if the end of the wanted range is not known.

## Go straight to

- size: a single block of 2 to 20 KB: **A**. Gain over B 1.22x, C 1.85-1.87x, D 1.11x, E 1.23-1.24x, F 1.18-1.19x, G 1.14-1.15x.
- size: about 4 blocks in a row: **D** (`rocksdb-143`). Gain over A 1.97-2.0x, B 1.43-1.44x, C 1.33-1.35x, E 1.17-1.19x, F 1.76x, G 1.51-1.57x.
  - If the end of the wanted range is not known: **C**. Gain over A 1.48x, B 1.06-1.08x, F 1.30-1.32x.
- size: dozens to hundreds of blocks in a row: **E** (`rocksdb-143`). Gain over A 6.5-12x, B 3.4-3.8x, C 1.87-1.98x, D 1.76-1.97x, F 1.49-2.4x, G 1.55-2.2x.
  - If the end of the wanted range is not known: **F** (`rocksdb-141`). Gain over A 2.7-8.2x, B 1.42-2.5x, C 0.77-1.33x. Slower than C in "32 blocks in a row" (compiled for plain x86-64).
- order: only every tenth block is wanted: **E** (`rocksdb-143`). Gain over A 2.3-2.4x, B 2.7-2.8x, C 2.5x, D 2.4-2.5x, F 1.73-1.76x, G 1.73-1.76x.
  - If the end of the wanted range is not known: **F** (`rocksdb-141`). Gain over A 1.35-1.38x, B 1.58-1.61x, C 1.42-1.43x.
- order: only every tenth block is wanted; use: the bytes read count (fewest KB): **A**. Gain over B 2.2x, C 5.3x, D 5.2x, E 7.1x, F 6.0x, G 5.8x.
- Anything else: **F** (`rocksdb-141`), the best over all measured cases without special needs. Gain over A 0.84-8.2x. Slower than A in "1 blocks in a row" (compiled for plain x86-64).

## Notes

- See the path `pages-missing-in-a-cache` if some of the blocks are already in a cache of the program.
- Measured with reads past the cache of the system: with its cache in between, small requests cost far less.
