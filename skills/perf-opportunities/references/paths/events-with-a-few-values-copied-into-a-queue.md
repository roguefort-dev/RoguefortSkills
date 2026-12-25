# Events with a few values copied into a queue

Problem: Copy events that hold a few values each into a queue, and free them when they leave it.

Search words: small buffer, inline storage, free list

## Versions

- **A**: each copy gets a block of its own from the allocator
- **B** `rocksdb-073`: room for seven values in the record, and a pointer to them or to a block
- **C** `abseil-095`: the values stand in the place of the pointer, and the count tells which form it is
- **D** `duckdb-064`: two values fit into the word of the pointer
- **E** `folly-085`: blocks of a fixed size from a list of free ones. Not if an event may have more values than a block of fixed size holds. Takes more memory.
- **F**: the copy points at the values of the source, which have a counter of their users. Not if the source changes its values after the copy, or its memory must not be kept.

## Go straight to

- size: 1 or 2 values: **F**. Gain over A 5.4-5.6x, B 1.49-1.53x, C 1.42-1.49x, D 1.43-1.46x, E 1.65-1.71x.
  - If the source changes its values after the copy, or its memory must not be kept: **D** (`duckdb-064`). Gain over A 3.8x, B 1.04-1.06x, C 0.99-1.03x, E 1.16-1.18x.
- size: 1 to 5 values: **F**. Gain over A 4.3-4.5x, B 1.58-1.59x, C 1.47-1.57x, D 3.4-3.5x, E 1.77-1.80x.
  - If the source changes its values after the copy, or its memory must not be kept: **C** (`abseil-095`). Gain over A 2.8-3.1x, B 1.01-1.07x, D 2.2-2.4x, E 1.15-1.21x.
- size: mostly 1 to 5 values, a few events with 20 to 60: **F**. Gain over A 4.4-4.7x, B 1.78-1.89x, C 1.72-1.86x, D 3.5-3.8x, E 1.79-1.91x.
  - If the source changes its values after the copy, or its memory must not be kept: **C** (`abseil-095`). Gain over A 2.4-2.7x, B 1.01-1.04x, D 1.97-2.1x, E 1.01-1.05x.
- size: 20 to 60 values: **F**. Gain over A 3.7-4.1x, B 3.8-4.2x, C 3.6-4.0x, D 3.6-4.0x, E 1.86-1.98x.
  - If the source changes its values after the copy, or its memory must not be kept: **E** (`folly-085`). Gain over A 1.97-2.1x, B 1.99-2.1x, C 1.88-2.0x, D 1.90-2.0x.
    - If an event may have more values than a block of fixed size holds: **A**. Gain over B 1.01-1.02x, C 0.96-0.98x, D 0.96-0.98x.
- use: bytes that the queue holds; size: 1 or 2 values (fewest bytes): **D** (`duckdb-064`). Gain over A 1.38x, B 3.0x, C 2.5x, E 17x, F 1.50x.
- use: bytes that the queue holds; size: up to 5 values in most events (fewest bytes): **F**. Gain over A 1.17-1.50x, B 2.0-2.3x, C 1.67-2.0x, D 1.07-1.41x, E 11x.
  - If the source changes its values after the copy, or its memory must not be kept: **D** (`duckdb-064`). Gain over A 1.06-1.09x, B 1.67-1.87x, C 1.43-1.56x, E 8.0-11x.
- Anything else: **C** (`abseil-095`), the best over all measured cases without special needs. Gain over A 1.02-3.9x.

## Notes

- See the path `mostly-tiny-sets` if the few values are a set that stays with its object.
- In B the pointer must be set again when a record moves.
- E writes behind the end of its block if an event has more values than fit. Test the number, and take a block from the allocator for longer ones.
- If several threads copy and free, the counter of F must be atomic. Here it is not.
