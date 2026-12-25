# Pairs of points that lie close

Problem: Find all pairs of points that differ by no more than a small tolerance on each axis.

Search words: spatial hash, grid, weld, sweep, epsilon

## Versions

- **A**: all pairs are compared
- **B**: a grid of cells in a hash table; the cells around a point are looked at
- **C**: the points are sorted along x; each is compared with those up to one tolerance further on
- **D** `cycles-008`: the points are sorted by x + y + z; each is compared with those up to three tolerances further on

## Go straight to

- size: any: **D** (`cycles-008`). Gain over A 2.5-92x, B 3.2-4.0x, C 0.97-1.08x.

## Notes

- See the path `points-at-the-same-place` if only points at exactly the same place count.
- See the path `points-that-keep-a-distance` if points that lie too near a kept one are dropped.
- If many points share almost the same x, sort by the sum; if many share almost the same sum, sort along an axis.
- Look a little further than one or three tolerances: the sums are rounded, and a pair at the edge could be missed.
