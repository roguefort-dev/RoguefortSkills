# Sum needed by the next pass

Problem: One pass of a compute kernel adds two arrays, and the next divides the result by its root mean square, which needs a sum over everything.

Search words: rms, partial sums, normalize

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: three dispatches: add, one workgroup for each row adds the squares, divide
- **B** `faiss-090`: four dispatches: add, a workgroup for each tile of 1,024 adds the squares, merge, divide
- **C** `faiss-090`: the same with tiles of 4,096
- **D** `ggmlvk-050`: two dispatches: the pass that adds also leaves a sum of squares for each tile of 1,024; in the next, every workgroup adds up all of these itself
- **E** `ggmlvk-050`: the same with tiles of 4,096
- **F** `ggmlvk-050`: the same with tiles of 16,384
- **G** `ggmlvk-050` + `faiss-090`: three dispatches: the pass that adds leaves the sums of tiles of 1,024, a short pass merges them, then divide
- **H** `ggmlvk-050` + `faiss-090`: the same with tiles of 4,096
- **I** `mgba-124` + `faiss-090`: the added arrays are never stored: the first pass adds them for the sums of tiles of 1,024, a short pass merges, the last pass adds them again and divides. Not if the sums of the two arrays are needed later.
- **J** `mgba-124` + `faiss-090`: the same with tiles of 4,096. Not if the sums of the two arrays are needed later.
- **K** `ncnnvk-035`: one dispatch: one workgroup for each row adds, sums and divides

## Go straight to

- size: one long row, a million numbers or more: **H** (`ggmlvk-050` + `faiss-090`). Gain over A 105-144x, B 1.07-1.34x, C 1.00-1.19x, D 1.57x, E 1.05-1.25x, F 1.12-3.5x, G 1.07-1.27x, I 1.03-1.08x, J 0.88-0.96x, K 228x. Slower than J in "1 rows of 4194304".
- size: a thousand rows or more, each of 1,000 to 4,000 numbers: **K** (`ncnnvk-035`). Gain over A 1.11-1.21x, D 1.48x, G 1.31x.

## Notes

- See the path `rows-shifted-and-scaled-by-their-statistics` if the numbers lie in a buffer already and the mean is needed too.
- One workgroup for a long row leaves the rest of the device idle, and its sum in 32 bits gets less exact with the length.
- Not exactly the same result: within rounding.
