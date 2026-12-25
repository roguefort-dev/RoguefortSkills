# Question that splits samples best

Problem: Among all thresholds of six small properties, find the one that splits a set of samples so that the symbols of both sides cost the fewest bits.

Search words: decision tree, entropy

## Versions

- **A**: for each threshold all samples are walked, both sides are counted and priced
- **B** `libjxl-014`: the samples are counted once by value; then the thresholds go up, and the counts of one value move from the right side to the left
- **C** `libjxl-014` + `faiss-015`: the same, but only the terms of symbols whose count changed are priced again
- **D** `libjxl-014` + `meshopt-016`: the samples are sorted by the property and change sides one by one
- **E** `libjxl-014` + `faiss-019`: equal samples are joined first, with a count, then as B
- **F** `libjxl-014` + `brotli-012`: a random tenth of the samples, then as B. Not exact.
- **G** `libjxl-014` + `highway-001`: a tenth in groups of eight neighbours from random places, then as B. Not exact.

## Go straight to

- size: about 60 samples: **C** (`libjxl-014` + `faiss-015`). Gain over A 3.1-5.5x, B 1.09-1.62x, D 0.99-1.16x, E 1.13-1.67x.
- size: 4,000 samples or more: **G** (`libjxl-014` + `highway-001`). Gain over A 76-241x, B 1.95-8.4x, C 3.5-20x, D 7.1-60x, E 3.4-19x, F 1.82-6.6x.
  - If the result must be exact: **B** (`libjxl-014`). Gain over A 39-89x, C 1.82-2.4x, D 3.5-7.5x, E 0.95-2.6x.
- Anything else: **B** (`libjxl-014`), the best over all measured cases without special needs. Gain over A 1.93-89x.

## Notes

- See the path `samples-split-again-and-again` if the same samples are priced many times.
- F and G were not tried with 60 samples, because a tenth of them tells too little. From 4,000 samples on, their split costs hardly any more bits.
- Groups of neighbours tell less than single samples if neighbours are alike. The samples here lay in no order.
- The counts must fit the table of costs: it needs an entry for each number up to the number of samples.
- With 60 samples in a build for plain x86-64, B to E take nearly the same time. With AVX-512 allowed C and D are equal and clearly ahead of B and E.
- Not exactly the same result: within a few hundredths of the cost for the versions marked as approximate; the others find the same split.
