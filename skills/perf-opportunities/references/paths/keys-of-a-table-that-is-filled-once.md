# Keys of a table that is filled once

Problem: A table that is filled once and then only read.

Search words: perfect hash, linear probing, robin hood, load factor

## Versions

- **A**: linear probing, an entry takes the first free slot
- **B** `clickhouse-065`: entries in the order of their hash, so a miss stops early
- **C** `abseil-081`: a tag for each slot, compared a group at a time

## Go straight to

- size: table fits the caches, up to 80% full: **C** (`abseil-081`). Gain over A 1.09-3.2x, B 0.94-3.0x.
- size: table fits the caches, more than 90% full; hits: all keys present: **C** (`abseil-081`). Gain over A 1.93-2.2x, B 2.4-2.5x.
- size: table fits the caches, more than 90% full; hits: half or more of the keys absent: **B** (`clickhouse-065`). Gain over A 1.76-2.5x, C 1.24-1.33x.
- size: table larger than the caches; hits: half or more of the keys present: **C** (`abseil-081`). Gain over A 0.66-1.40x, B 0.75-1.87x. Slower than A in "8192 KB, 50% full, 0% absent" (compiled for plain x86-64), B in "8192 KB, 50% full, 0% absent" (compiled for plain x86-64).
- size: table larger than the caches; hits: nearly all keys absent: **C** (`abseil-081`). Gain over A 1.84-3.9x, B 0.69-3.1x. Slower than B in "8192 KB, 93% full, 100% absent" (compiled with AVX-512).
- use: the filling itself counts: **A**. Gain over B 1.10-2.1x, C 1.00-2.4x.
- Anything else: **C** (`abseil-081`), the best over all measured cases without special needs. Gain over A 0.42-3.9x. Slower than A in "filling, 64 KB, 50% full" (compiled for plain x86-64).

## Notes

- See the path `short-text-keys-in-a-table` if the keys are texts.
- See the path `absent-keys-and-table-fill` if the table grows, or you can choose how full it gets.
- See the path `hash-table-nearly-full` if entries are added all the time and memory is short.
- One value marks an empty slot: a real key with that value needs a place of its own.
