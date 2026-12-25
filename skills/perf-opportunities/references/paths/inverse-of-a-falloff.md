# Inverse of a falloff

Problem: Turn random numbers into distances by inverting a falloff that is the sum of two exponentials, where r is wanted for a given u = 1 - exp(-r) / 4 - 3 * exp(-r / 3) / 4.

Search words: inverse cdf, importance sampling, subsurface, closed form

## Versions

- **A**: steps of Newton until the change is tiny, with an exponential in each
- **B**: forty halvings of an interval, with an exponential in each
- **C** `duckdb-099`: a formula: the exponential is the root of a cubic equation, taken with a logarithm and a hyperbolic sine
- **D**: the same equation solved with a cube root and a logarithm. Not exact.
- **E** `libvips-033`: a table of 1,025 evenly spaced results, two neighbours mixed by the fraction. Not exact.
- **F** `supercollider-035` + `libvips-033`: the same table, but start and slope of each piece are stored side by side. Not exact.
- **G** `libvips-033`: a table over the square root of 1 - u, so that the pieces are short where the curve is steep; two neighbours mixed. Not exact.

## Go straight to

- use: a list of independent numbers: **F** (`supercollider-035` + `libvips-033`). Gain over A 62-70x, B 582-586x, C 16-19x, D 15-17x, E 1.02-1.23x, G 1.59-1.60x.
  - If the result must be exact: **C** (`duckdb-099`). Gain over A 3.7x, B 31-35x.
- use: each number depends on the last distance: **F** (`supercollider-035` + `libvips-033`). Gain over A 11-13x, B 87-89x, C 5.0-5.7x, D 5.0-5.9x, E 1.14-1.18x, G 1.51-1.67x.
  - If the result must be exact: **C** (`duckdb-099`). Gain over A 2.3x, B 16-17x.
- use: the largest error counts (fewest largest error): **C** (`duckdb-099`). Gain over A 1.35x, B 1.45x, D 4.1x, E 624x, F 624x, G 5.6x.
- Anything else: **C** (`duckdb-099`), the best over all measured cases without special needs. Gain over A 2.3-3.7x.

## Notes

- See the path `colour-of-a-temperature` if smooth curves of one input are worked out, and none has to be inverted.
- The values were cut off at u = 0.9964. Nearer to 1 the distance grows without end, and an evenly spaced table is of no use there.
- D loses digits at large distances, because it subtracts two nearly equal numbers there.
- Not exactly the same result: within about 0.00005 for A to C, 0.00014 for D, 0.0002 for G and 0.02 for E and F, on distances from 0 to 16 in single precision.
