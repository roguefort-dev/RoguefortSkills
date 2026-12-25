# Insert while the table grows

Problem: Insert new keys into a hash table that has to grow while it is in use, and look keys up afterwards.

Search words: incremental rehash

## Versions

- **A**: chains of nodes; when the table is full, a table of twice the size is filled with all entries at once
- **B** `redis-027`: the old and the new table stay side by side; each insert moves one more bucket
- **C** `redis-027`: the same, but the end mark is zero, so the new table comes empty from the system and needs no filling
- **D**: one flat array with linear search, which doubles and moves all entries when it is three quarters full
- **E** `dragonfly-026`: segments of 1,024 slots behind a small directory that is indexed by the top bits of the hash; a full segment is split in two

## Go straight to

- use: all inserts together count; size: up to about 500,000 keys: **A**. Gain over B 1.11-1.19x, C 1.12-1.29x, D 1.20-1.42x, E 1.76-1.90x.
- use: all inserts together count; size: millions of keys: **D**. Gain over A 1.56-1.61x, B 1.78-1.80x, C 1.79-1.88x, E 1.69-1.81x.
- use: the longest wait of a single insert counts: **E** (`dragonfly-026`). Gain over A 8.6-1016x, B 2.3-40x, C 2.2-5.0x, D 13-240x.
- use: lookups count: **D**. Gain over A 1.16-1.44x, B 1.29-1.82x, C 1.28-1.86x, E 1.08-1.27x.
- Anything else: **E** (`dragonfly-026`), the best over all measured cases without special needs. Gain over A 0.53-1016x. Slower than A in "500000 keys, insert" (compiled for plain x86-64).

## Notes

- The inserts here do not test whether the key is there already. D and E use zero as the mark of an empty slot, so the key zero needs a place of its own.
- With B and C a lookup must search both tables while entries are moving. The move goes on only when something is inserted.
- The directory of E still doubles now and then, but it holds only one small number for each segment.
- E never ends when more entries than a segment can hold have the same hash, for instance one key that is put in again and again. Test for the key first, or let such a segment grow.
