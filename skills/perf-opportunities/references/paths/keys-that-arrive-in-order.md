# Keys that arrive in order

Problem: Insert keys into a tree with sorted leaves when they often arrive in rising order.

Search words: b-tree, bulk load, fill factor

## Versions

- **A**: the leaf is searched for each key, and a full leaf is split in halves
- **B** `h2o-013`: the last leaf is tried before any search; a full leaf is split in halves
- **C** `highway-011` + `h2o-013`: the same, but a full last leaf stays full and the new key opens a new leaf
- **D** `postgresql-015` + `h2o-013`: a leaf also remembers where the last key went; if the new key comes right behind it, the leaf is split at this place

## Go straight to

- order: all keys rise: **C** (`highway-011` + `h2o-013`). Gain over A 3.4-6.2x, B 1.53-1.78x, D 1.07-1.08x.
- order: several sources, each of which rises: **D** (`postgresql-015` + `h2o-013`). Gain over A 2.8-3.5x, B 2.8-3.4x, C 2.6-3.3x.
- order: random, or rising with neighbours mixed: **A**. Gain over B 0.93-1.01x, C 0.91-1.00x, D 0.91-1.01x.
- order: all keys rise; use: lookups and walks after the inserts: **D** (`postgresql-015` + `h2o-013`). Gain over A 0.97-2.3x, B 0.97-2.0x, C 0.99-1.16x.
- order: several sources, each of which rises; use: lookups and walks after the inserts: **D** (`postgresql-015` + `h2o-013`). Gain over A 1.00-2.8x, B 1.00-1.90x, C 1.04-2.1x.
- order: random, or rising with neighbours mixed; use: lookups and walks after the inserts: **A**. Gain over B 0.86-1.01x, C 0.85-1.12x, D 0.96-1.55x. Slower than B in "1000000 keys, rising, 16 neighbours mixed, walk over all, per key" (compiled with AVX-512), C in "1000000 keys, rising, 16 neighbours mixed, walk over all, per key" (compiled for plain x86-64).
- order: all keys rise; use: memory counts (highest share): **C** (`highway-011` + `h2o-013`). Gain over A 1.99-2.0x, B 1.99-2.0x, D 1.00x.
- order: several sources, each of which rises; use: memory counts (highest share): **D** (`postgresql-015` + `h2o-013`). Gain over A 1.74-2.0x, B 1.74-2.0x, C 1.69-1.93x.
- Anything else: **D** (`postgresql-015` + `h2o-013`), the best over all measured cases without special needs. Gain over A 0.65-5.7x. Slower than A in "1000000 keys, rising, 16 neighbours mixed, walk over all, per key" (compiled for plain x86-64).

## Notes

- A full leaf must be split at the first key that later arrives inside its range. Leave some room if such keys are common.
- After keys with neighbours mixed, D leaves some leaves out of order in memory and of different lengths. A walk over a tree of a million keys takes longer then.
