# Ranges put into shared slots

Problem: Give items that are in use during ranges of time as few shared places as possible: two items share a place only if their ranges do not overlap.

Search words: register allocation, linear scan, interval

## Versions

- **A**: every pair of groups is tried and joined if nothing overlaps
- **B**: each group is tried only with the ones at distance 1, 2, 4 and so on. Not if the number of places counts too.
- **C**: each item is tried only with the last 8 places. Not if the number of places counts too.
- **D**: each item is tried with every place, one after the other
- **E** `pebble-007`: the items are sorted by their start; a heap gives the place that becomes free first

## Go straight to

- shape: one range for each item; use: time counts: **E** (`pebble-007`). Gain over A 3.1-22x, B 2.3-5.2x, C 1.49-5.3x, D 2.2-13x.
- shape: up to 4 ranges for each item; use: time counts: **E** (`pebble-007`). Gain over A 4.1-66x, B 2.9-5.2x, C 1.50-4.5x, D 3.2-34x. The heap treats an item as in use from its first to its last moment, and so needs more places than the versions that look at each range.
- shape: one range for each item; use: as few places as possible (fewest places): **E** (`pebble-007`). Gain over A 1.00-1.07x, B 1.41-6.7x, C 1.00-35x, D 1.00-1.20x.
- shape: up to 4 ranges for each item; use: as few places as possible (fewest places): **A**. Gain over B 1.17-4.2x, C 0.99-14x, D 0.99-1.16x, E 0.99-1.40x.
- Anything else: **E** (`pebble-007`), the best over all measured cases without special needs. Gain over A 3.1-66x.

## Notes

- Not exactly the same result: within the number of places: every result is right, but some versions need more places than others.
