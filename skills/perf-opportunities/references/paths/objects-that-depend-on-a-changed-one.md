# Objects that depend on a changed one

Problem: One of up to 64 things changes; find and mark all units that depend on it. Between two changes some units are replaced.

Search words: invalidation, reverse index, dependency tracking

## Versions

- **A**: the units are linked in a list; each is opened, and its word of 64 bits is tested
- **B**: an array of pointers to the units; each unit is opened
- **C** `pcsx2-180`: the units themselves stand in one array; each is opened
- **D** `varnish-038`: the words of all units stand in an array of their own; a unit is opened only if its bit is set
- **E** `varnish-038`: the same, but the words of 64 units are joined with OR first, and one branch skips them all
- **F** `dolphin-261`: for each thing a hash set of the units that depend on it, kept up to date when a unit is replaced

## Go straight to

- rate: units are hardly ever replaced between two changes: **F** (`dolphin-261`). Gain over A 7.2-94650x, B 2.8-3453x, C 3.8-5010x, D 3.4-964x, E 1.25-289x.
- rate: about one unit in a hundred is replaced before each change: **E** (`varnish-038`). Gain over A 2.5-313x, B 1.20-11x, C 1.41-18x, D 1.00-4.6x, F 0.80-6.6x. Slower than F in "300 units, things that hardly anybody uses, 3 replaced" (compiled for plain x86-64).
- Anything else: **F** (`dolphin-261`), the best over all measured cases without special needs. Gain over A 2.3-94650x.

## Notes

- See the path `objects-held-by-clients` if the question is who holds an object, and holds end all the time.
- With more than 64 things several share a bit; then test the unit itself after a hit in A to E.
- The words in D and E are copies: write both when a unit is replaced.
- In C a unit moves when the array grows, so nobody may keep its address.
