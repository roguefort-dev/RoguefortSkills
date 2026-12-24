# Keys of a table that is filled once

Problem: A table that is filled once and then only read.

## Versions

- **A**: linear probing, an entry takes the first free slot
- **B** `clickhouse-065`: entries in the order of their hash, so a miss stops early
- **C** `abseil-081`: a tag for each slot, compared a group at a time

## Go straight to

- table in the caches, most keys present: **C** (`abseil-081`). Faster than A 1.58-2.2x, B 1.85-2.8x.
- table in the caches, up to 80% full: **C** (`abseil-081`). Faster than A 1.08-3.2x, B 0.95-3.0x.
- table in the caches, more than 90% full and many keys absent: **B** (`clickhouse-065`). Faster than A 1.77-2.6x, C 1.25-1.34x.
- table larger than the caches, most keys absent: **C** (`abseil-081`). Faster than A 1.47-2.0x, B 0.82-2.6x. Slower in some cases than B (most in "8192 KB, 93% full, 100% absent", all instructions).
- table larger than the caches, most keys present: **A** (as described above). Faster than B 1.1-1.99x, C 0.99-1.72x.
