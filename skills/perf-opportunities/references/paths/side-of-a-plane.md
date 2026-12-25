# Side of a plane

Problem: Test for many points or vectors whether their product with a direction is above zero.

Search words: dot product, normalize, half space, backface

## Versions

- **A**: the direction is normalised first, then the sign of the product is taken
- **B** `embree-040`: the direction is used as it is

## Go straight to

- shape: one direction for all points: **A**. Gain over B 0.88-1.23x. Slower than B in "16 points, one axis, ns per point" (compiled for plain x86-64).
- shape: a direction of its own for each vector: **B** (`embree-040`). Gain over A 1.01-1.80x.
- Anything else: **B** (`embree-040`), the best over all measured cases without special needs. Gain over A 0.81-1.80x. Slower than A in "16 points, one axis, ns per point" (compiled with AVX-512).

## Notes

- See the path `cosine-above-a-limit` if the product is compared with another limit than zero.
- This holds for the sign only. If the distance to the plane is used as well, the direction has to be normalised.
- Not exactly the same result: within rounding for products close to zero; for a direction so long or so short that its square overflows or vanishes, A can be wrong and B is right.
