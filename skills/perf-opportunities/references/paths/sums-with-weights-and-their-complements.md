# Sums with weights and their complements

Problem: Fit two end colours to a list of items with weights w: this takes the sums of w*w, w*(1-w), (1-w)*(1-w), and of the colours times w and times 1-w.

Search words: least squares, endpoint, bc1, accumulate, covariance

## Versions

- **A**: all five sums, one item after the other
- **B** `astcenc-040`: three sums are made in the loop; the ones with 1-w follow at the end by difference
- **C** `astcenc-040` + `faiss-017`: the same, and the plain sums of the colours come from an earlier step. Not if the plain sums of the colours are not known beforehand.
- **D**: all five sums, eight items at a time. Needs AVX2. Needs a storage order of its own.
- **E** `astcenc-040`: eight items at a time, the sums with 1-w by difference. Needs AVX2. Needs a storage order of its own.
- **F** `astcenc-040` + `faiss-017`: the same, with the plain sums known. Needs AVX2. Needs a storage order of its own. Not if the plain sums of the colours are not known beforehand.

## Go straight to

- use: speed counts: **F** (`astcenc-040` + `faiss-017`). Gain over A 2.6-4.9x, B 2.1-4.3x, C 1.94-3.7x, D 1.09-2.1x, E 1.02-1.49x.
  - On a processor without AVX2: **B** (`astcenc-040`). Gain over A 1.29-1.31x, C 0.96-0.98x.
- use: exactness counts; size: about 4,000 items with weights close to one, in 32-bit floats (fewest thousandths): **D**. Gain over A 19x, B 592x, C 592x, E 18x, F 18x.
  - On a processor without AVX2: **A**. Gain over B 32x, C 32x.

## Notes

- See the path `one-of-two-models-that-is-read` if several models are fitted and only one is read.
- See the path `statistics-of-a-block-and-its-parts` if a whole, its parts and the rests are wanted.
- D to F need the channels in lists of their own, and here a number of items that is a multiple of eight.
- Not exactly the same result: within rounding: sums made by difference lose digits when there are many items and most weights are close to one.
