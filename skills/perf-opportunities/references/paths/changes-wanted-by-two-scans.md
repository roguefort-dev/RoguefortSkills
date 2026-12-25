# Changes wanted by two scans

Problem: A short task that comes often and a long scan both need the parts that changed since their own last look; every write marks the part.

Search words: change detection, dirty bit, ecs

## Versions

- **A**: two maps with a byte for each part, every write marks both
- **B**: one map marked by the writes; the short task passes its marks on to a second map while a scan runs
- **C** `libuv-020`: one byte for each part with a bit for each reader, each reader clears its own bit
- **D** `bevy-027`: the time of the last write for each part and the newest one for each block; nobody clears anything

## Go straight to

- use: writes and collections together:
  - Compiled for plain x86-64: **A**. Gain over B 0.92-1.06x, C 0.90-1.10x, D 0.71-1.83x. Slower than C in "1048576 parts, 500 writes between tasks, scan during 10 of 10" (compiled for plain x86-64), D in "1048576 parts, 500 writes between tasks, scan during 3 of 10" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D** (`bevy-027`). Gain over A 1.19-2.8x, B 1.16-2.7x, C 1.20-2.6x.
- use: only the time of a write counts: **C** (`libuv-020`). Gain over A 1.06-1.70x, B 0.99-1.01x, D 1.08-1.42x.
- Anything else: **D** (`bevy-027`), the best over all measured cases without special needs. Gain over A 0.55-2.8x. Slower than A in "16384 parts, 500 writes between tasks, scan during 3 of 10" (compiled for plain x86-64).

## Notes

- See the path `changes-since-the-last-look` if there is only one kind of reader.
