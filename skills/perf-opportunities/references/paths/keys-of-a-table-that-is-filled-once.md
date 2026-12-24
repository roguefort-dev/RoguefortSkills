# Keys of a table that is filled once

Problem: A table that is filled once and then only read.

## Versions

- **A**: linear probing, an entry takes the first free slot
- **B** `clickhouse-065`: entries in the order of their hash, so a miss stops early
- **C** `abseil-081`: a tag for each slot, compared a group at a time

## Go straight to

- size: table fits the caches, up to 80% full: **C** (`abseil-081`). Gain over A 1.08-3.2x, B 0.95-3.0x.
- size: table fits the caches, more than 90% full; hits: all keys present: **C** (`abseil-081`). Gain over A 1.95-2.0x, B 2.4-2.5x.
- size: table fits the caches, more than 90% full; hits: half or more of the keys absent: **B** (`clickhouse-065`). Gain over A 1.77-2.6x, C 1.25-1.34x.
- size: table larger than the caches; hits: half or more of the keys present: **A**. Gain over B 0.87-1.99x, C 0.74-1.72x. Slower than B in "8192 KB, 93% full, 50% absent" (compiled with AVX-512), C in "8192 KB, 93% full, 50% absent" (compiled for plain x86-64).
- size: table larger than the caches; hits: nearly all keys absent: **C** (`abseil-081`). Gain over A 1.47-2.0x, B 0.82-2.6x. Slower than B in "8192 KB, 93% full, 100% absent" (compiled with AVX-512).
- use: the filling itself counts: **A**. Gain over B 1.05-2.2x, C 1.24-2.2x.
- Anything else: **C** (`abseil-081`), the best over all measured cases without special needs.

## Notes

- See the path `short-text-keys-in-a-table` if the keys are texts.
- See the path `absent-keys-and-table-fill` if the table grows, or you can choose how full it gets.
- See the path `hash-table-nearly-full` if entries are added all the time and memory is short.
- One value marks an empty slot: a real key with that value needs a place of its own.
