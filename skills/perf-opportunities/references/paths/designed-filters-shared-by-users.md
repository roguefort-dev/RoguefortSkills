# Designed filters shared by users

Problem: Hand out a filter that takes long to design; many users ask for the same ones, and they come and go.

Search words: lru, reference count, plan cache

## Versions

- **A**: a new design for each user
- **B** `fftw-012`: one filter for each kind with a count of its users, dropped by the last one
- **C**: a list with a limit in order of use; only the oldest entry is looked at, and if it is in use the list grows. Not if the limit of the list must hold.
- **D** `rocksdb-102`: filters without a user stand in a list of their own, and the oldest of it is dropped when there is no room
- **E** `dolphin-035`: shared and never dropped. Takes more memory.
- **F** `memcached-060`: a list with a limit; up to 50 entries from the oldest on are looked at until one is free

## Go straight to

- size: fewer kinds than the limit of the list; use: speed counts: **D** (`rocksdb-102`). Gain over A 176-200x, B 72-80x, C 0.91-1.06x, E 1.01x, F 1.05x.
- size: more kinds than the limit of the list; use: speed counts: **E** (`dolphin-035`). Gain over A 3.4-42x, B 1.82-31x, C 1.46-13x, D 1.67-14x, F 1.61-14x.
  - If memory is tight: **C**. Gain over A 1.67-3.8x, B 1.21-2.4x, D 0.99-1.70x, F 1.00-1.55x.
    - If the limit of the list must hold: **F** (`memcached-060`). Gain over A 1.52-3.1x, B 1.11-2.2x, D 0.97-1.14x.
- size: any; use: the number of filters kept counts (fewest filters kept on average): **B** (`fftw-012`). Gain over A 1.09-1.64x, C 1.96-6.1x, D 1.03-6.1x, E 1.96-30x, F 1.25-6.1x.
- Anything else: **F** (`memcached-060`), the best over all measured cases without special needs. Gain over A 1.52-190x.

## Notes

- See the path `oldest-unused-cache-entry` if the limit is firm and thousands of entries come and go.
- With E bound the number of kinds, above all if a user from outside can choose them.
- C can grow to several times its limit; part of its speed comes from that.
- No filter that is in use may be dropped, so D and F can also stand above the limit for a time.
