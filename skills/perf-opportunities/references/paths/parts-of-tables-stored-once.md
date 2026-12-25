# Parts of tables stored once

Problem: Put many constant tables into one block of memory and note where each one begins.

Search words: constant pool, alignment, suffix

## Versions

- **A**: each table is appended
- **B** `luajit-030`: a hash map finds a whole equal table that is there already
- **C** `vectorscan-105`: the block is searched for the bytes of the new table, whole or as a part of others. Not if there are more than a few dozen tables.
- **D** `vectorscan-105`: the same search with an index of all pieces of 16 bytes

## Go straight to

- use: the size of the block counts; shape: all tables differ (fewest KB): **A**. Gain over B 1.00x, C 1.00x, D 1.00x.
- use: the size of the block counts; shape: many tables are equal, none is a part of another (fewest KB): **B** (`luajit-030`). Gain over A 1.75-2.1x, C 1.00x, D 1.00x.
- use: the size of the block counts; shape: many tables are equal, and some are parts of others (fewest KB): **D** (`vectorscan-105`). Gain over A 2.3-2.5x, B 1.12-1.18x, C 1.00x.
- use: the time to build the block counts: **A**. Gain over B 5.3-11x, C 9.7-1106x, D 7.4-46x.

## Notes

- The tables must be constant, and a part must begin at a place that is good enough for its type.
- The index finds only parts of at least 16 bytes that begin at a multiple of 16.
- Not exactly the same result: within the place of a table in the block; what is read there is the same.
