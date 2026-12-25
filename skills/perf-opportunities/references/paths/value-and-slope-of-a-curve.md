# Value and slope of a curve

Problem: Compute the value, the slope and the second slope of a cubic curve in three dimensions at given positions.

Search words: spline, bezier, horner, derivative, hermite

## Versions

- **A**: three sums over the four control points, written with a loop over the coordinates
- **B**: one vector of 4 floats for each result, with the coordinates in its lanes
- **C** `embree-049`: one vector for each coordinate, with the three results in its lanes; turned back at the end
- **D**: four positions at a time, one in each lane: the control points are turned, or spread over the lanes if all four positions lie on one curve; the results are turned back. Not if the positions come one at a time.
- **E** `embree-049`: one vector of 8 floats with the value in its lower and the slope in its upper half; the second slope in a vector of 4. Not if the processor has no AVX.
- **F**: the same with eight positions at a time. Not if the positions come one at a time. Not if the processor has no AVX.

## Go straight to

- shape: each position lies on a curve of its own: **F**. Gain over A 2.2-3.3x, B 1.25-2.1x, C 1.79-2.2x, D 1.01-1.30x, E 1.12-1.80x.
  - If the positions come one at a time: **E** (`embree-049`). Gain over A 1.80-1.99x, B 1.11-1.14x, C 1.20-1.60x.
    - If the processor has no AVX: **B**. Gain over A 1.76-1.78x, C 1.43x.
- shape: 8 positions or more lie on each curve:
  - Compiled for plain x86-64: **D**. Gain over A 2.6-2.7x, B 1.50-1.53x, C 2.1-2.2x, E 1.33-1.36x, F 1.13-1.18x.
    - If the positions come one at a time: **E** (`embree-049`). Gain over A 1.96-1.98x, B 1.12-1.13x, C 1.59-1.60x.
      - If the processor has no AVX: **B**. Gain over A 1.75-1.77x, C 1.42-1.44x.
  - Compiled with AVX-512 allowed: **F**. Gain over A 5.0-5.3x, B 3.2-3.4x, C 3.3-3.5x, D 1.57-1.66x, E 2.8-2.9x.
    - If the positions come one at a time: **E** (`embree-049`). Gain over A 1.80-1.81x, B 1.14x, C 1.20x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.58-1.78x.

## Notes

- See the path `cubic-curve-read-at-a-moving-place` if a curve through equally spaced samples is read.
- The four coordinates of a point must lie side by side in memory, with one unused.
- D works on 4 positions at a time and F on 8; what is left over needs one of the other versions. Control points and results lie as in A; stored with the coordinates apart, D and F would not have to turn them, which was not measured.
- Without AVX, D is the best version as soon as four positions are at hand.
- Not exactly the same result: within 1e-5 for control points between 0 and 1.
