# Rows shifted and scaled by their statistics

Problem: A compute kernel brings each row of a matrix to mean zero and deviation one: mean, variance, then every number minus the mean and divided by the deviation.

Search words: layer norm, normalization, standard score

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: four dispatches with a barrier between them: mean, squared distances into a buffer, their sum, then the division
- **B** `mgba-124`: three dispatches: the squared distances are added up at once and never stored
- **C** `polars-058`: two dispatches: one workgroup for each row reads it once, in pieces of up to 512 numbers kept in registers, and merges mean and squared distances of the pieces; the second dispatch applies them
- **D** `ncnnvk-035`: one dispatch: a workgroup reads its row for the mean, again for the variance, and again to write the result
- **E** `ncnnvk-035` + `volk-020`: one dispatch, the statistics in one read: sum and sum of squares. Not if the mean may be far from zero.
- **F** `ncnnvk-035` + `volk-020`: the same, but the first number of the row is subtracted before the sums
- **G** `ncnnvk-035` + `polars-058`: one dispatch, the statistics in one read: pieces of the row are merged as in C
- **H** `faiss-090` + `polars-058`: three dispatches: a workgroup for each tile of 512 numbers, a merge of the tiles of a row, then the division
- **I** `faiss-090` + `polars-058`: the same with tiles of 4,096 numbers

## Go straight to

- size: rows of about 64 numbers: **D** (`ncnnvk-035`). Gain over A 2.9x, B 1.97x, C 1.48x, E 1.00x, F 1.04x, G 0.99x.
- size: thousands of rows of about 1,000 numbers, 16 MB in all: **C** (`polars-058`). Gain over A 3.0-3.1x, B 2.1x, D 1.49x, E 1.29x, F 1.24x, G 1.16x, H 1.05x.
- size: thousands of rows of about 1,000 numbers, 128 MB in all: **G** (`ncnnvk-035` + `polars-058`). Gain over A 3.0x, B 1.57x, C 1.29x, D 1.27x, E 1.20x, F 1.17x, H 1.31x.
- size: at most a few dozen rows, each of 65,536 numbers or more: **I** (`faiss-090` + `polars-058`). Gain over A 9.9-540x, B 9.2-539x, C 58x, D 13-809x, E 551x, F 555x, G 5.4-342x, H 1.76x.
- Anything else: **G** (`ncnnvk-035` + `polars-058`), the best over all measured cases without special needs. Gain over A 1.58-3.0x.

## Notes

- See the path `sum-needed-by-the-next-pass` if the row is first made by another pass, and a single sum over it is needed.
- See the path `variance-of-array` if a processor does it, or only the variance is wanted.
- See the path `variance-of-whole-numbers` if a processor needs the variance of whole numbers.
- E loses its digits if the mean is large against the deviation. With a mean of 1,000 its error was too large to be timed at all. F was not tested there; it relies on a first number that lies near the others.
- One workgroup for each row uses only its own lanes. With few rows most of the device has nothing to do, so split the rows into tiles.
- Not exactly the same result: within rounding.
