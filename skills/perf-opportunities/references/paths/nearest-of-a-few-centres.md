# Nearest of a few centres

Problem: Find the nearest of a few centres for each item.

## Versions

- **A**: item by item, centre by centre
- **B**: one item, one centre in a vector register
- **C** `faiss-067`: one item against 8 centres at once
- **D**: 8 items at once, all distances stored, then the smallest looked for
- **E** `astcenc-057`: 8 items at once, the best so far kept in an array
- **F** `astcenc-057` + `faiss-063`: 8 items at once, the best so far kept in registers
- **G** `astcenc-057` + `faiss-063` + `faiss-016`: the same, distance from lengths and products

## Go straight to

- squared distances: **G** (`astcenc-057` + `faiss-063` + `faiss-016`). Faster than A 6.0-34x, B 3.4-7.3x, C 4.5-52x, D 4.3-53x, E 1.04-1.95x, F 0.94-1.23x.
- small differences between large coordinates matter: **F** (`astcenc-057` + `faiss-063`). Faster than A 5.4-30x, B 3.6-6.2x, C 3.7-45x, D 3.9-44x, E 0.93-1.64x. Lengths and products lose digits there.
