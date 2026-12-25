# Curves mostly outside the view

Problem: Cut curves into lines that are flat enough, for a view that shows only a part of them.

Search words: bezier, flatten, tessellation, tolerance, clip

## Versions

- **A**: every curve is halved until its pieces are flat
- **B** `embree-007`: the box of the whole curve is tested once; a curve outside becomes one line
- **C** `harfbuzz-044`: the box of every piece is tested until one lies inside; a piece outside becomes one line
- **D** `harfbuzz-044`: the box of every piece is tested, also below a piece that lies inside

## Go straight to

- hits: all curves in the view: **A**. Gain over B 1.02-1.14x, C 1.17-1.49x, D 2.1-2.5x.
- hits: a part of the outline in the view, or some curves with control points far outside: **C** (`harfbuzz-044`). Gain over A 2.0-8.4x, B 2.1-6.0x, D 0.89-1.80x. Slower than D in "200 curves, a tenth in the view, ns per curve" (compiled with AVX-512).
- hits: all curves outside the view: **B** (`embree-007`). Gain over A 48-86x, C 1.70-2.2x, D 1.44-1.77x.
- Anything else: **C** (`harfbuzz-044`), the best over all measured cases without special needs. Gain over A 0.67-40x. Slower than A in "12 curves, small ones, all in the view, ns per curve" (compiled for plain x86-64).

## Notes

- See the path `thin-slanted-items-in-a-tree` if rays are tested against many thin items.
- Not exactly the same result: within the lines outside the view: what is seen is the same.
