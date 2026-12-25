# Pairs between two trees

Problem: Find all overlapping pairs between the items of two trees of boxes.

Search words: collision, bvh, broadphase

## Versions

- **A**: two nodes that overlap: the node of the first tree is always opened
- **B**: the node of the second tree is always opened
- **C** `box2d-005`: both nodes are opened at once
- **D** `embree-005`: the larger of the two nodes is opened
- **E**: one query in the first tree for each item of the second
- **F**: one query in the second tree for each item of the first
- **G**: nodes with four children, tested four at a time; the first tree is always opened. Needs a storage order of its own.
- **H** `box2d-005`: nodes with four children; both are opened at once. Needs a storage order of its own.
- **I** `embree-005`: nodes with four children; the larger one is opened. Needs a storage order of its own.

## Go straight to

- shape: both sets are alike in number and size, or thinly spread: **H** (`box2d-005`). Gain over A 3.2-8.2x, B 3.6-10x, C 2.2-2.6x, D 2.6-3.1x, E 3.0-6.3x, F 3.1-6.5x, G 1.50-4.0x, I 1.43-1.66x.
  - If the storage order is given: **C** (`box2d-005`). Gain over A 1.39-3.2x, B 1.54-4.0x, D 1.12-1.21x, E 1.29-2.5x, F 1.31-2.5x.
- shape: the first set is much smaller, or its items are much larger: **H** (`box2d-005`). Gain over A 1.08-1.90x, B 2.9-16x, C 1.08-2.1x, D 1.23-2.0x, E 2.0-12x, F 1.25-1.82x, G 1.05-1.28x, I 1.05-1.15x.
  - If the storage order is given: **A**. Gain over B 1.74-11x, C 0.96-1.09x, D 1.03-1.14x, E 1.53-8.5x, F 0.92-1.26x.
- shape: the second set is much smaller, or its items are much larger: **H** (`box2d-005`). Gain over A 2.8-14x, B 1.37-1.56x, C 1.23-1.50x, D 1.42-1.90x, E 1.20-1.71x, F 2.2-14x, G 1.91-9.1x, I 1.03-1.14x.
  - If the storage order is given: **E**. Gain over A 2.3-9.5x, B 0.91-1.14x, C 0.88-1.06x, D 1.10-1.19x, F 1.86-8.0x. Slower than C in "100K with 300, ns per item" (compiled for plain x86-64).
- shape: one set lies crowded in a corner of the other: **I** (`embree-005`). Gain over A 0.94-64x, B 1.08-49x, C 0.96-1.49x, D 0.84-1.31x, E 1.05-30x, F 1.04-47x, G 0.95-32x, H 1.02-1.13x. Slower than D in "1K with dense 50K in its corner, ns per item" (compiled for plain x86-64).
  - If the storage order is given: **D** (`embree-005`). Gain over A 0.89-49x, B 0.93-50x, C 1.06-1.14x, E 0.90-30x, F 0.97-36x. Slower than A in "1K with dense 50K in its corner, ns per item" (compiled with AVX-512).
- Anything else: **C** (`box2d-005`), the best over all measured cases without special needs. Gain over A 0.84-44x. Slower than A in "1K with dense 50K in its corner, ns per item" (compiled with AVX-512).

## Notes

- See the path `queries-for-some-kinds-of-items` if there is one tree and single query boxes, and only some kinds of items count.
- Always opening the same tree is many times slower if that tree is the large or the crowded one. Opening the larger node is never far behind and needs no knowledge of the sets.
- Decide what happens when one of the two nodes is a leaf: then the other one is opened.
- In two of four runs of the build with AVX-512 the nodes with four children were much slower, for a reason that is not known. Then they lost to two children in about half of the cases with unequal sets, but never with sets that are alike. Measure both on your machine.
- Treat an empty tree by itself, and with four children for each node also a tree with a single item: it has no inner node.
- Not exactly the same result: within the order of the pairs.
