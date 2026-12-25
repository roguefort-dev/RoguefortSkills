# Curves cut by a window

Problem: Turn curves into points under a matrix and keep the points that lie in the visible window.

Search words: bezier, frustum culling, tessellation, affine transform

## Versions

- **A**: every point is mapped and tested
- **B** `meshopt-005`: the four control points are mapped; their box says outside, inside or crossing
- **C** `meshopt-005` + `skia-043`: a box made in advance for each curve is mapped by its four corners and compared with the window
- **D** `meshopt-005` + `filament-001`: the box made in advance is mapped by its centre and half its size
- **E** `meshopt-005`: the window is mapped back once for each matrix and compared with the box made in advance

## Go straight to

- hits: the window shows little; rate: a new matrix for each curve:
  - Compiled for plain x86-64: **B** (`meshopt-005`). Gain over A 7.8-8.2x, C 1.19-1.24x, D 1.03-1.10x, E 2.1-2.3x.
  - Compiled with AVX-512 allowed: **C** (`meshopt-005` + `skia-043`). Gain over A 14x, B 1.21-1.22x, D 1.00-1.02x, E 1.77-1.80x.
- hits: the window shows little; rate: 8 curves or more for each matrix: **E** (`meshopt-005`). Gain over A 11-19x, B 1.15-1.63x, C 1.04-1.80x, D 1.04-1.36x.
- hits: the window shows about a quarter: **B** (`meshopt-005`). Gain over A 1.59-3.1x, C 0.95-1.12x, D 0.92-1.12x, E 0.82-1.79x. Slower than E in "256 curves for each matrix, upright, window shows a quarter, ns per curve" (compiled for plain x86-64).
- hits: the window shows everything:
  - Compiled for plain x86-64: **A**. Gain over B 1.15-1.26x, C 1.13-1.30x, D 1.11-1.23x, E 1.00-1.12x.
  - Compiled with AVX-512 allowed: **B** (`meshopt-005`). Gain over A 1.19-1.26x, C 1.06-1.12x, D 1.01-1.05x, E 1.22-1.39x.
- Anything else: **B** (`meshopt-005`), the best over all measured cases without special needs. Gain over A 0.79-14x. Slower than A in "1 curves for each matrix, upright, window shows all, ns per curve" (compiled for plain x86-64).

## Notes

- The boxes need a small margin, since a point can be rounded to just outside of them; it must grow with the size of the coordinates.
- A box made in advance must be made again when its curve changes. B needs none.
- Mapping the window back needs a matrix that can be inverted, and a turned window gets a larger box, so more curves pass.
- The matrix has no perspective here. With one, the centre and half the size (D) give a wrong box, and the others need care for points behind the viewer.
