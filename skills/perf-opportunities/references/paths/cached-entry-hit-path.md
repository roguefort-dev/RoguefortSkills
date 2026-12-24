# Cached entry hit path

Problem: Several threads read entries that are already cached: find the entry, take a reference, use it, give it back.

## Versions

- **A**: the reader is taken out of a slot under a lock and put back; each part of the entry is looked up apart
- **B**: the same slot, but both parts come from one lookup
- **C**: the entry is found in the map and its own lock is taken, because handles exist that may drop it
- **D** `pebble-090`: the entry is published once and never changed; a hit only counts a reference
- **E** `pebble-092`: no handles and no lock in the entry: a lookup in a map of shards and a counted reference
- **F**: a handle that skips the lookup, with a lock of its own and a weak reference. Not if a good part of the uses finds the entry by its key: each of them must then take the lock of the entry, as in C.

## Go straight to

- threads: 1: **F**. Gain over A 4.0-4.2x, B 2.1x, C 2.0-2.1x, D 1.61-1.67x, E 1.58-1.63x.
  - If a good part of the uses finds the entry by its key: each of them must then take the lock of the entry, as in C: **E** (`pebble-092`). Gain over A 2.6x, B 1.31-1.34x, C 1.26x, D 1.02x.
- threads: 4 to 12: **F**. Gain over A 2.7-3.6x, B 2.0-2.2x, C 1.91-2.2x, D 1.62-1.79x, E 1.58-1.69x.
  - If a good part of the uses finds the entry by its key: each of them must then take the lock of the entry, as in C: **E** (`pebble-092`). Gain over A 1.71-2.2x, B 1.27-1.29x, C 1.19-1.33x, D 1.03-1.06x.
- Anything else: **E** (`pebble-092`), the best over all measured cases without special needs.

## Notes

- See the path `stored-entry-decoded-under-a-lock` if the entry must be decoded at each use.
- An entry that was published once must not be changed; a new version needs a new entry.
- A handle keeps no entry alive: if the entry was dropped, look it up again.
- Put each lock in a cache line of its own: packed, the lookup took up to 1.4x as long with 4 threads and 1.5x with 12.
- Threads on two dies of one processor took about 2.5x as long as on one, for every version.
