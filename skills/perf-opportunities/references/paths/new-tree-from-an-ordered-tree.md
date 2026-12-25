# New tree from an ordered tree

Problem: Make a new balanced tree from an existing one, with the elements in reverse order or with every value changed so that the order stays.

Search words: map, persistent

## Versions

- **A**: for the reverse order: a walk in order, each element inserted at the front of the new tree
- **B**: for changed values: a walk in order, each element inserted by comparison
- **C**: for changed values: a walk in order, each element inserted at the end
- **D** `dotnet-013`: the tree is copied node by node, with left and right exchanged for the reverse order
- **E** `duckdb-019`: the elements go into an array, and the tree is built from the middle of each range
- **F** `duckdb-019`: the same from the middle, but the elements come straight from the walk, without the array

## Go straight to

- size: up to about 10,000 elements: **D** (`dotnet-013`). Gain over A 1.06-1.86x, B 1.05-2.3x, C 1.04-2.3x, E 0.86-2.0x, F 1.09-2.0x. Slower than E in "reverse order, 10000 elements" (compiled with AVX-512).
- size: hundreds of thousands of elements: **E** (`duckdb-019`). Gain over A 2.5-2.6x, B 2.8-2.9x, C 2.8-2.9x, D 1.35-1.42x, F 1.41-1.44x.
- Anything else: **D** (`dotnet-013`), the best over all measured cases without special needs. Gain over A 1.06-1.86x.

## Notes

- Not exactly the same result: within the shape: order and content are the same, but D keeps the shape of the old tree, which may be a few levels higher than a tree built anew.
