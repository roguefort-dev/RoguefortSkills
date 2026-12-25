# Slow work for one key at a time

Problem: Slow work belongs to a key, such as making a missing file, and two threads must never do it for the same key at the same time.

Search words: keyed lock, sharded lock, single flight, striped

## Versions

- **A**: one lock for the whole table is held while the work runs
- **B** `sqlite-176`: a table holds a lock and a count of users for each key in work; the last user removes the entry
- **C** `sqlite-176`: a table holds a lock for each key that was ever asked for. Not if the set of keys has no limit: the table never gives a lock back.
- **D** `rocksdb-106`: a fixed array of 64 locks; a hash of the key picks one, and it is held while the work runs
- **E** `tigerbeetle-021`: who finds the key in work waits for that run and takes its result. Not if each caller needs a result made after its own call began, or a failed run must not fail for all who wait.

## Go straight to

- threads: one: **A**. Gain over B 1.00-1.19x, C 1.00-1.04x, D 0.98-1.01x, E 0.98-1.18x.
- threads: several; size: work of a fraction of a microsecond: **D** (`rocksdb-106`). Gain over A 2.2-10x, B 4.1-22x, C 1.59-7.5x, E 3.6-20x.
- threads: several; size: work of many microseconds; order: keys spread evenly over thousands: **B** (`sqlite-176`). Gain over A 8.6-9.0x, C 1.03-1.07x, D 1.18-1.19x, E 1.01-1.13x.
- threads: several; size: work of many microseconds; order: some keys asked for again and again: **E** (`tigerbeetle-021`). Gain over A 7.5-7.9x, B 2.6-3.2x, C 2.5-3.3x, D 2.7-3.2x.
  - If each caller needs a result made after its own call began, or a failed run must not fail for all who wait: **B** (`sqlite-176`). Gain over A 2.5-2.9x, C 0.93-1.07x, D 0.98-1.06x.
- Anything else: **D** (`rocksdb-106`), the best over all measured cases without special needs. Gain over A 0.99-10x.

## Notes

- See the path `threads-share-computed-tiles` if each thread asks for several keys at once.
- In D two keys can have the same lock. Work for one key that asks for a second one can then wait for itself for ever; the same holds for A.
- In B, C and E every call takes the lock of the table for a moment, which is most of the time when the work is short.
- The work was 0.2 or 15 microseconds of arithmetic, on at most 8 threads with a core each. Work that waits for a disk was not measured.
