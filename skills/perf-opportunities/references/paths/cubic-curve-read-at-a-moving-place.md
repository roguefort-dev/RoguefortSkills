# Cubic curve read at a moving place

Problem: Read a smooth curve through points at a place that moves from sample to sample.

Search words: spline, interpolation, hermite, automation

## Versions

- **A**: a binary search for each sample, then the coefficients of the segment are worked out
- **B** `haproxy-080`: the last interval and the next one are tested before the search
- **C** `haproxy-080` + `sqlite-086`: the last interval, the next and the one before are tested before the search
- **D** `haproxy-080`: the coefficients of the last segment are kept as long as the place stays inside it, else the search
- **E** `haproxy-080` + `sqlite-086`: the kept segment, then its neighbours, then the search
- **F** `supercollider-035`: the coefficients of all segments are made in advance, then the search. Not if the points change nearly as often as the curve is read. Takes more memory.
- **G** `supercollider-035` + `haproxy-080`: all made in advance; the last interval and the next one before the search. Not if the points change nearly as often as the curve is read. Takes more memory.
- **H** `supercollider-035` + `haproxy-080` + `sqlite-086`: all made in advance; the last segment is tested by its own ends, then the neighbours. Not if the points change nearly as often as the curve is read. Takes more memory.
- **I** `supercollider-035`: all made in advance; a table of even steps leads to a segment nearby, and a few steps to the right one. Not if the points change nearly as often as the curve is read. Takes more memory.

## Go straight to

- size: up to about 64 points; order: the place glides slowly: **D** (`haproxy-080`). Gain over A 6.4-7.6x, B 5.6-6.8x, C 5.6-6.8x, E 0.95-1.00x, F 1.97-3.5x, G 1.06-1.22x, H 1.01-1.10x, I 1.92-2.5x.
- size: about 4,000 points; order: the place glides slowly: **I** (`supercollider-035`). Gain over A 4.4-5.3x, B 2.6-2.9x, C 2.5-2.8x, D 3.3-3.8x, E 1.79-2.1x, F 3.7-5.2x, G 2.3-2.6x, H 1.71-1.95x.
  - If the points change nearly as often as the curve is read: **E** (`haproxy-080` + `sqlite-086`). Gain over A 2.4-2.5x, B 1.38-1.47x, C 1.34-1.40x, D 1.77-1.84x.
- size: about 8 points; order: the place swings through the whole curve: **G** (`supercollider-035` + `haproxy-080`). Gain over A 2.7-3.2x, B 2.7-3.3x, C 2.7-3.2x, D 1.47-1.71x, E 1.49-1.74x, F 1.17-1.24x, H 1.04-1.05x, I 1.19-1.54x.
  - If the points change nearly as often as the curve is read: **D** (`haproxy-080`). Gain over A 1.82-1.90x, B 1.86-1.93x, C 1.84-1.89x, E 1.01-1.02x.
- size: 64 points or more; order: the place swings through the whole curve: **I** (`supercollider-035`). Gain over A 3.1-12x, B 2.8-13x, C 3.1-13x, D 2.9-12x, E 3.0-12x, F 2.2-11x, G 2.1-12x, H 2.2-12x.
  - If the points change nearly as often as the curve is read: **A**. Gain over B 0.90-1.08x, C 0.97-1.07x, D 0.93-1.02x, E 0.95-1.10x. Slower than B in "64 points, swings" (compiled for plain x86-64).
- order: random places: **I** (`supercollider-035`). Gain over A 4.4-12x, B 4.2-13x, C 4.2-13x, D 3.7-13x, E 3.9-13x, F 3.4-12x, G 3.1-12x, H 3.3-13x.
  - If the points change nearly as often as the curve is read: **A**. Gain over B 0.96-1.06x, C 0.97-1.11x, D 0.84-1.06x, E 0.88-1.10x. Slower than D in "8 points, random" (compiled with AVX-512), E in "8 points, random" (compiled with AVX-512).
- Anything else: **D** (`haproxy-080`), the best over all measured cases without special needs. Gain over A 0.94-7.6x.

## Notes

- See the path `repeated-key-lookup` if you look up entries of a sorted table and no curve is read.
- See the path `value-and-slope-of-a-curve` if the slope of a curve with control points is wanted too.
- Coefficients made in advance take about three times the memory of the points and must be made again when a point changes.
- The table of even steps gets slow where many points crowd into one step. A place outside of the curve must be clamped first in every version; I steps past the end of the points even at the last point itself.
- In I, the number of even steps is a power of two and the places run from 0 to 1. With another scale, rounding can lead one segment too far: then also test one step to the left.
