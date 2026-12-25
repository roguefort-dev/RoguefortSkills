# Class of each sample by a tree

Problem: Find the leaf of a decision tree for each sample of a row, where some inputs of the tests are the same for the whole row.

Search words: predicate, random forest, gradient boosting

## Versions

- **A**: one test for each step, with a branch
- **B** `ffmpeg-075`: the next node is selected without a branch
- **C** `embree-020`: two levels in each node: three tests, then one of four children
- **D** `embree-020` + `redis-061`: the same in nodes of 28 instead of 48 bytes
- **E** `embree-020`: three levels in each node: seven tests, one of eight children
- **F** `libjxl-026`: for each row the tests on its fixed inputs are resolved first and a smaller tree is built; then one test for each step
- **G** `libjxl-026` + `embree-020`: the smaller tree with two levels in each node
- **H** `libjxl-026` + `libjxl-032`: the smaller tree becomes a table over the one input left, which is clamped to its ends. Not if more than one input changes inside a row.
- **I** `libjxl-026` + `x264-057`: the smaller tree becomes a list of thresholds; the number of those passed is counted in vectors. Not if more than one input changes inside a row. Needs AVX2.

## Go straight to

- shape: about 4 levels, a third of the tests on fixed inputs: **F** (`libjxl-026`). Gain over A 1.05-1.19x, B 1.03-1.23x, C 1.02-1.15x, D 1.07-1.21x, E 1.00-1.15x, G 1.24-1.69x.
- shape: about 9 levels, half of the tests on fixed inputs, several other inputs: **F** (`libjxl-026`). Gain over A 1.86-2.4x, B 1.86-2.4x, C 1.52-1.89x, D 1.62-1.92x, E 1.67-2.2x, G 1.29-1.68x.
- shape: 9 levels or more, at most a third of the tests on fixed inputs, several other inputs: **E** (`embree-020`). Gain over A 1.35-1.82x, B 1.38-1.83x, C 1.07-1.87x, D 1.16-2.0x, F 1.44-4.3x, G 1.33-8.0x.
- shape: one input besides the fixed ones, dozens of tests left: **I** (`libjxl-026` + `x264-057`). Gain over A 2.1-9.8x, B 2.1-9.8x, C 1.65-7.9x, D 1.75-8.4x, E 1.71-8.2x, F 1.55-6.3x, G 1.99-5.4x, H 1.42-4.4x.
  - If more than one input changes inside a row: **F** (`libjxl-026`). Gain over A 1.34-1.65x, B 1.36-1.65x, C 1.05-1.28x, D 1.13-1.38x, E 1.10-1.34x, G 0.85-1.30x. Slower than G in "tree of 8 levels, one input besides the fixed, rows of 1024: ns per sample" (compiled with AVX-512).
- shape: one input besides the fixed ones, hundreds of tests left; size: rows of about 64: **E** (`embree-020`). Gain over A 1.29-1.33x, B 1.32-1.36x, C 1.25-1.27x, D 1.36-1.37x, F 3.2-3.4x, G 5.2-5.4x, H 5.2-5.3x, I 3.9-4.0x.
- shape: one input besides the fixed ones, hundreds of tests left; size: rows of about 1,000: **H** (`libjxl-026` + `libjxl-032`). Gain over A 3.4-3.7x, B 3.6-3.7x, C 3.4-3.5x, D 3.7x, E 2.7x, F 3.9-4.1x, G 4.3-4.4x, I 1.78-2.3x.
  - If more than one input changes inside a row: **E** (`embree-020`). Gain over A 1.27-1.34x, B 1.34-1.35x, C 1.25-1.28x, D 1.36x, F 1.43-1.49x, G 1.58-1.60x.
- Anything else: **E** (`embree-020`), the best over all measured cases without special needs. Gain over A 1.03-1.82x.

## Notes

- The time to cut the tree is in the figures: it is paid once for each row, so short rows gain less.
- H needs a whole number whose thresholds lie close enough for a table.
- H and I take the thresholds in rising order: a test that the tests above it have already decided must be removed first, or they give another leaf.
- This was measured with whole numbers. With real numbers write "larger than" in every version: "not larger" sends a value that is not a number to the other side.
