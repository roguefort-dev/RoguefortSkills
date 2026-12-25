# Queries of mixed directions

Problem: Follow many rays through a tree of boxes, in batches of eight.

Search words: bvh, ray stream, packet, coherence

## Versions

- **A**: batches in the order in which the rays arrive
- **B**: one ray at a time
- **C** `embree-081`: a small bucket for each of the 8 direction signs, run as soon as it holds eight
- **D** `duckdb-021`: a counting sort by direction signs, then batches. Not if a ray must be answered before many others have arrived.
- **E** `meshopt-003`: a full sort by direction and by place along a space-filling curve, then batches. Not if a ray must be answered before many others have arrived.

## Go straight to

- order: neighbours start close together, in like or in any directions: **A**. Gain over B 1.29-2.9x, C 1.01-1.63x, D 1.08-1.63x, E 1.01-1.60x.
- order: neighbours have nothing in common: **B**. Gain over A 1.27-1.82x, C 1.26-1.81x, D 1.25-1.79x, E 0.65-1.66x. Slower than E in "2000 items, 16384 rays, nothing in common, ns per ray" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `batches-of-mixed-kinds` if the kinds need different code and not only different directions.
- See the path `batch-that-falls-apart` if groups of eight are given, and they come apart on the way through the tree.
- Here the box test takes a minimum and a maximum, so rays of one sign save nothing in it. A bucket holds a ray back until it is full.
- Not exactly the same result: within rounding: a ray that just touches a box may be judged otherwise when it goes alone (B).
