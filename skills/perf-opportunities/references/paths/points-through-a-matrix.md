# Points through a matrix

Problem: Map points of a plane through 3 x 3 matrices, of which most only move or scale.

Search words: fast path, inverse, affine transform, dispatch

## Versions

- **A**: the general formula with a division for every point
- **B** `mgba-182` + `filament-025`: the kind of the matrix is worked out for each point, then a short formula is chosen
- **C** `mgba-182` + `filament-025`: the kind is worked out once in each call, and a loop with the short formula runs over all points
- **D** `sqlite-082` + `filament-025`: the kind is stored in the matrix after the first use, and the loop is taken from a table; every change of the matrix clears the kind. Not if a change of the matrix can go unnoticed.
- **E** `cmsisdsp-004` + `sqlite-082`: a function for one point without a loop, with the stored kind; it knows only two formulas, with and without the division. Not if a call can have more than one point. Not if a change of the matrix can go unnoticed.

## Go straight to

- size: 1 point in a call; use: a matrix serves many calls: **E** (`cmsisdsp-004` + `sqlite-082`). Gain over A 1.09-1.53x, B 1.42-3.8x, C 1.26-3.4x, D 0.93-2.4x.
  - If a call can have more than one point: **A**. Gain over B 0.98-3.5x, C 0.83-3.1x, D 0.61-2.2x. Slower than C in "moves, 1 points for each call, ns per point" (compiled for plain x86-64), D in "moves, 1 points for each call, ns per point" (compiled for plain x86-64).
- size: 1 point in a call; use: the matrix is new in each call: **A**. Gain over B 0.92-3.8x, C 0.95-3.0x, D 0.99-3.9x, E 0.88-2.1x. Slower than E in "turns, 1 points for each call, matrix set again, ns per point" (compiled for plain x86-64).
- size: about 4 points in a call; use: a matrix serves many calls; shape: matrices of one kind that need no division: **D** (`sqlite-082` + `filament-025`). Gain over A 1.35-2.0x, B 2.3-3.7x, C 1.19-1.51x.
  - If a change of the matrix can go unnoticed: **C** (`mgba-182` + `filament-025`). Gain over A 1.13-1.48x, B 1.94-2.5x.
- size: about 4 points in a call; use: the matrix is new in each call; shape: matrices of one kind that need no division: **C** (`mgba-182` + `filament-025`). Gain over A 1.21-1.36x, B 1.98-2.6x, D 0.99-1.80x.
- size: about 4 points in a call; shape: matrices of several kinds in no order: **A**. Gain over B 2.7-3.8x, C 1.92-2.2x, D 1.44-2.8x.
- size: 4 points or more in a call; shape: every matrix needs the division: **A**. Gain over B 1.78-14x, C 1.00-1.31x, D 1.00-1.70x.
- size: 100 points or more in a call; shape: most matrices need no division: **C** (`mgba-182` + `filament-025`). Gain over A 1.03-4.5x, B 5.4-26x, D 0.85-1.01x. Slower than D in "mostly moves and scales, 100 points for each call, ns per point" (compiled with AVX-512).
- Anything else: **C** (`mgba-182` + `filament-025`), the best over all measured cases without special needs. Gain over A 0.32-4.5x. Slower than A in "mostly moves and scales, 1 points for each call, ns per point" (compiled with AVX-512).

## Notes

- See the path `points-through-many-matrices` if one point goes through many matrices.
- See the path `inverse-and-product-of-simple-matrices` if matrices are multiplied or inverted.
- The first test for the kind compares all numbers of the matrix with zero and one, so a matrix that is only nearly simple takes the general formula.
- In the measurement the compiler is kept from moving the test of version B out of the loop.
- The stored kind is written at the first use, so a matrix that several threads read needs its kind worked out when it is set, or an atomic one.
- Where the matrix was set again, the versions with a stored kind took much longer with AVX-512 allowed, although they do nearly the same steps as version C. Probably the matrix was read with wider loads than it had just been written with; do not take this as the cost of storing the kind.
- Not exactly the same result: within the sign of zero, for finite numbers; with infinity or NaN the short formulas give other results.
