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

- threads: 1: **F**. Gain over A 4.3-4.7x, B 2.2-2.3x, C 2.1-2.4x, D 1.72-1.79x, E 1.63-1.73x.
  - If a good part of the uses finds the entry by its key: each of them must then take the lock of the entry, as in C: **E** (`pebble-092`). Gain over A 2.6-2.7x, B 1.35-1.36x, C 1.32-1.38x, D 1.04-1.05x.
- threads: 4 to 12: **F**. Gain over A 1.47-4.0x, B 0.89-2.4x, C 1.00-2.3x, D 0.85-1.95x, E 0.67-1.94x. Slower than B in "4 threads, both parts of an entry read" (compiled for plain x86-64), D in "4 threads, both parts of an entry read" (compiled for plain x86-64), E in "4 threads, both parts of an entry read" (compiled for plain x86-64).
  - If a good part of the uses finds the entry by its key: each of them must then take the lock of the entry, as in C:
    - Compiled for plain x86-64: **E** (`pebble-092`). Gain over A 2.1-2.2x, B 1.25-1.33x, C 1.33-1.49x, D 1.27-1.29x.
    - Compiled with AVX-512 allowed: **D** (`pebble-090`). Gain over A 2.4-2.5x, B 1.45-1.98x, C 1.42-1.88x, E 1.18-1.36x.
- Anything else: **E** (`pebble-092`), the best over all measured cases without special needs.

## Notes

- See the path `stored-entry-decoded-under-a-lock` if the entry must be decoded at each use.
- An entry that was published once must not be changed; a new version needs a new entry.
- A handle keeps no entry alive: if the entry was dropped, look it up again.
- D and E do nearly the same work, E a little less. With 4 threads the measured order of D, E and F differs between the builds, and the code shows no reason for it: measure on your machine.
