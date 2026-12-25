# Cheap bound before exact distance

Problem: Find the distance from a point to the nearest of many shapes.

Search words: culling, sphere, signed distance, sdf

## Versions

- **A**: the exact distance to every shape
- **B** `embree-007`: a circle around each shape; distance to the centre (with a root) minus radius, and the exact distance only if that is below the best so far
- **C** `embree-007`: the same test with both sides squared, no root
- **D** `embree-007` + `faiss-059`: the squared test for four shapes at a time in a vector; those that pass are tested once more with the present best
- **E** `embree-007` + `jolt-004`: one pass finds the shape with the nearest centre and measures it first; then the squared test for all

## Go straight to

- size: about 50 shapes; shape: large shapes that overlap, or of few parts: **C** (`embree-007`). Gain over A 1.56-4.9x, B 1.00-1.07x, D 0.95-1.14x, E 1.01-1.14x.
- size: about 50 shapes; shape: small ones with about 30 parts each: **E** (`embree-007` + `jolt-004`). Gain over A 19x, B 2.3x, C 2.3x, D 2.3x.
- size: 1,000 shapes or more: **D** (`embree-007` + `faiss-059`). Gain over A 9.3-303x, B 1.15-6.5x, C 1.08-4.5x, E 1.28-9.1x.
- Anything else: **D** (`embree-007` + `faiss-059`), the best over all measured cases without special needs. Gain over A 1.37-303x.

## Notes

- See the path `candidates-after-improvement` if a cheap test has already left a few candidates in a mask.
- Round the radius up a little: a circle that is too small by a rounding error loses the nearest shape.
- If two shapes are equally near, the versions may name different ones; the distance is the same.
- With many thousands of shapes that stay in place, a tree or a grid does not look at all of them.
- D reads whole groups of four: fill up the arrays of circles, and leave out the places behind the last shape.
