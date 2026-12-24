# Nearest of a few centres

Problem: Find the nearest of a few centres for each item.

## Versions

- **A**: item by item, centre by centre
- **B**: one item, one centre in a vector register
- **C** `faiss-067`: one item against 8 centres at once. Needs AVX2.
- **D**: 8 items at once, all distances stored, then the smallest looked for. Needs AVX2.
- **E** `astcenc-057`: 8 items at once, the best so far kept in an array. Needs AVX2.
- **F** `astcenc-057` + `faiss-063`: 8 items at once, the best so far kept in registers. Needs AVX2.
- **G** `astcenc-057` + `faiss-063` + `faiss-016`: the same, distance from lengths and products. Not if small differences between large coordinates matter (the products lose those digits). Needs AVX2.

## Go straight to

- size: any: **G** (`astcenc-057` + `faiss-063` + `faiss-016`). Gain over A 6.0-34x, B 3.4-7.3x, C 4.5-52x, D 4.3-53x, E 1.04-1.95x, F 0.94-1.23x.
  - If small differences between large coordinates matter (the products lose those digits): **F** (`astcenc-057` + `faiss-063`). Gain over A 5.4-30x, B 3.6-6.2x, C 3.7-45x, D 3.9-44x, E 0.93-1.64x.
    - On a processor without AVX2: **B**. Gain over A 1.48-6.2x.

## Notes

- C: fill the last group of 8 centres with copies of a real one, or ignore the places without a centre.
- D to G write 8 labels at a time: round the arrays up to a multiple of 8.
- If all distances of an item are NaN or infinite, its label means nothing: test for that.
- Not exactly the same result: within rounding: with small whole numbers as coordinates all versions choose the same centre.
