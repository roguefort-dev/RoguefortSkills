# Nearest of a few centres

Problem: Find the nearest of a few centres for each item.

Search words: k-means, centroid, euclidean, argmin, vector quantization

## Versions

- **A**: item by item, centre by centre
- **B**: one item, one centre in a vector register
- **C** `faiss-067`: one item against 8 centres at once. Needs AVX2.
- **D**: 8 items at once, all distances stored, then the smallest looked for. Needs AVX2.
- **E** `astcenc-057`: 8 items at once, the best so far kept in an array. Needs AVX2.
- **F** `astcenc-057` + `faiss-063`: 8 items at once, the best so far kept in registers. Needs AVX2.
- **G** `astcenc-057` + `faiss-063` + `faiss-016`: the same, distance from lengths and products. Not if small differences between large coordinates matter (the products lose those digits). Needs AVX2.

## Go straight to

- size: any: **G** (`astcenc-057` + `faiss-063` + `faiss-016`). Gain over A 6.3-34x, B 3.4-7.3x, C 4.5-53x, D 4.1-55x, E 1.04-2.0x, F 0.93-1.24x.
  - If small differences between large coordinates matter (the products lose those digits): **F** (`astcenc-057` + `faiss-063`). Gain over A 5.6-30x, B 3.7-6.1x, C 3.7-45x, D 4.4-45x, E 0.98-1.86x.
    - On a processor without AVX2: **B**. Gain over A 1.52-6.1x.

## Notes

- C: fill the last group of 8 centres with copies of a real one, or ignore the places without a centre.
- D to G write 8 labels at a time: round the arrays up to a multiple of 8.
- If all distances of an item are NaN or infinite, its label means nothing: test for that.
- Not exactly the same result: within rounding: with small whole numbers as coordinates all versions choose the same centre.
