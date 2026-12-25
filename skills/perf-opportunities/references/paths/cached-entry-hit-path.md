# Cached entry hit path

Problem: Several threads read entries that are already cached: find the entry, take a reference, use it, give it back.

Search words: lock-free, reference count, pin, buffer pool

## Versions

- **A**: the reader is taken out of a slot under a lock and put back; each part of the entry is looked up apart
- **B**: the same slot, but both parts come from one lookup
- **C**: the entry is found in the map and its own lock is taken, because handles exist that may drop it
- **D** `pebble-090`: the entry is published once and never changed; a hit only counts a reference
- **E** `pebble-092`: no handles and no lock in the entry: a lookup in a map of shards and a counted reference
- **F**: a handle that skips the lookup, with a lock of its own and a weak reference. Not if a good part of the uses finds the entry by its key: each of them must then take the lock of the entry, as in C.

## Go straight to

- threads: 1: **E** (`pebble-092`). Gain over A 3.8x, B 1.94-1.95x, C 1.93-1.94x, D 1.10-1.11x, F 1.02x.
- threads: 4 to 12: **F**. Gain over A 3.2-3.4x, B 2.0-2.1x, C 1.94-2.2x, D 1.83-2.0x, E 1.83-1.96x.
  - If a good part of the uses finds the entry by its key: each of them must then take the lock of the entry, as in C: **E** (`pebble-092`). Gain over A 1.62-1.86x, B 1.03-1.15x, C 0.99-1.19x, D 1.00-1.04x.
- Anything else: **E** (`pebble-092`), the best over all measured cases without special needs. Gain over A 1.62-3.8x.

## Notes

- See the path `stored-entry-decoded-under-a-lock` if the entry must be decoded at each use.
- An entry that was published once must not be changed; a new version needs a new entry.
- A handle keeps no entry alive: if the entry was dropped, look it up again.
- Put each lock in a cache line of its own: packed, the lookup took up to 1.4x as long with 4 threads and 1.5x with 12.
- Threads on two dies of one processor took about 2.5x as long as on one, for every version.
