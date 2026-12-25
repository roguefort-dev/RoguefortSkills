# Versions with few changed objects

Problem: A set of objects is kept in several versions that are used in turn, so that readers never see half a change; at each change the next version gets the new data and everything else it lacks.

Search words: double buffering, triple buffer, copy-on-write, frame data

## Versions

- **A**: every object that did not change is copied
- **B** `bevy-031`: an object is copied again until all versions have it, then no more
- **C** `bevy-031`: a stamp for each object and version; only what is older than the source is copied
- **D** `pebble-041`: a bit for each object says what a version lacks; only set bits are visited
- **E** `duckdb-146`: a version is a list of pointers; objects that did not change are shared. Not if the objects of a version must lie in one piece.

## Go straight to

- size: two objects of 1 KB; use: one changes: **E** (`duckdb-146`). Gain over A 1.18-1.20x, B 1.11-1.25x, C 1.16-1.17x, D 1.46-1.53x.
  - If the objects of a version must lie in one piece: **A**. Gain over B 0.94-1.05x, C 0.98-0.99x, D 1.22-1.30x.
- size: 16 objects of 1 KB; use: one changes: **B** (`bevy-031`). Gain over A 4.6-4.7x, C 1.27-1.33x, D 1.02-1.03x, E 1.12-1.31x.
- size: about a thousand objects of 1 KB; use: one changes: **D** (`pebble-041`). Gain over A 259-264x, B 10-16x, C 11-13x, E 26x.
- size: objects of 256 KB; use: one changes: **E** (`duckdb-146`). Gain over A 2.0-13x, B 1.63-3.1x, C 1.36-3.3x, D 1.56-3.4x.
  - If the objects of a version must lie in one piece: **C** (`bevy-031`). Gain over A 1.39-3.9x, B 0.90-1.27x, D 0.88-1.16x. Slower than D in "16 objects of 256 KB, one changes: ns for one change" (compiled for plain x86-64).
- use: half of the objects or all of them change: **E** (`duckdb-146`). Gain over A 0.77-1.88x, B 0.82-1.97x, C 0.87-1.82x, D 0.98-2.0x. Slower than A in "2 objects of 1 KB, all change: ns for one change" (compiled with AVX-512), B in "2 objects of 1 KB, all change: ns for one change" (compiled for plain x86-64), C in "2 objects of 1 KB, all change: ns for one change" (compiled with AVX-512).
  - If the objects of a version must lie in one piece: **A**. Gain over B 0.88-1.16x, C 0.81-1.13x, D 0.84-1.29x. Slower than B in "16 objects of 1 KB, half change: ns for one change" (compiled for plain x86-64), C in "16 objects of 256 KB, all change: ns for one change" (compiled with AVX-512), D in "16 objects of 1 KB, half change: ns for one change" (compiled for plain x86-64).
- Anything else: **D** (`pebble-041`), the best over all measured cases without special needs. Gain over A 0.77-264x. Slower than A in "2 objects of 1 KB, one changes: ns for one change" (compiled for plain x86-64).

## Notes

- See the path `history-of-changing-values` if old versions are kept to be read later.
- In E every read goes through a pointer: with many small objects reading gets slower, with large ones it does not.
- E needs memory for each changed object while a reader still holds the old one, and somebody who frees it.
