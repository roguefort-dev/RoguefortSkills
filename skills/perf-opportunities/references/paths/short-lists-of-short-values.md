# Short lists of short values

Problem: Keep many short lists of byte strings of 1 to 20 bytes; append to them, read a value by its number and walk through them.

Search words: listpack, packed, small object, redis, compact encoding

## Versions

- **A**: a linked list with a node for each value
- **B**: an array for each list, in which every value is a block of its own
- **C** `redis-059`: one block for each list with length and bytes of all values in a row; above 1,024 bytes it becomes an array as in B. Not if a value can be longer than 255 bytes.
- **D** `postgresql-078`: the bytes of all values in a row, the lengths in an array beside them, and the place of each eighth value. Not if a value can be longer than 255 bytes.
- **E** `redis-015`: a linked list of blocks of 512 bytes, each with several values in a row. Not if a value can be longer than 255 bytes.

## Go straight to

- use: values are appended; size: lists of 4: **B**. Gain over A 1.36-1.52x, C 1.12-1.20x, D 1.23-1.34x, E 1.25-1.37x.
- use: values are appended; size: lists of 16 to 64: **C** (`redis-059`). Gain over A 1.96-3.4x, B 1.38-2.1x, D 1.07-1.26x, E 0.98-1.56x.
  - If a value can be longer than 255 bytes: **B**. Gain over A 1.42-1.64x.
- use: values are appended; size: lists of 400: **D** (`postgresql-078`). Gain over A 4.4-5.2x, B 2.7-3.1x, C 3.0-3.5x, E 1.33-1.51x.
  - If a value can be longer than 255 bytes: **B**. Gain over A 1.65-1.72x.
- use: one value is read by its number: **B**. Gain over A 1.84-460x, C 1.20-22x, D 1.19-4.6x, E 1.83-19x.
- use: whole lists are walked; size: all lists fit into the cache: **B**. Gain over A 1.04-5.1x, C 1.00-2.2x, D 1.07-1.23x, E 1.63-2.6x.
- use: whole lists are walked; size: many lists of 4 to 16: **C** (`redis-059`). Gain over A 2.4-6.4x, B 1.09-1.90x, D 0.98-2.0x, E 1.25-4.7x.
  - If a value can be longer than 255 bytes: **B**. Gain over A 2.2-5.7x.
- use: whole lists are walked; size: many lists of 64 to 400: **D** (`postgresql-078`). Gain over A 25-60x, B 2.8-6.5x, C 1.31-5.9x, E 1.93-4.4x.
  - If a value can be longer than 255 bytes: **B**. Gain over A 8.6-12x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.04-460x.

## Notes

- C and D take less than half of the memory of B in lists of 16 values and more, E in lists of 64 and more; with lists of 4, E takes more than B. C saves only as long as the list is one block. A takes the most.
- D keeps places in 16 bits, so a list may hold 64 KB of bytes.
- Changing or removing a value in the middle was not timed; in C, D and E it moves the bytes behind it.
