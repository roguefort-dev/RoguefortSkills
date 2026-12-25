# Matrix that may have a fast transform

Problem: Multiply vectors of floats by a square matrix that is given at run time as a list of values and often is a Hadamard matrix (one size of value, regular signs).

Search words: walsh, butterfly, matrix vector, rotation

## Versions

- **A**: a row of the matrix times the vector for each output, four rows or four vectors at a time
- **B** `cmsisdsp-021`: one input at a time is multiplied by its row of the matrix and added to all outputs
- **C** `ggmlvk-010`: sums and differences of pairs in rounds, each with twice the distance of the one before; the matrix is not read. Not if the caller cannot say that it is a Hadamard matrix.
- **D** `ggmlvk-010`: the same, but three rounds in one pass over eight values at a time. Not if the caller cannot say that it is a Hadamard matrix.
- **E** `ggmlvk-010`: each call compares all values of the matrix with the pattern, then goes on as D, or as A if one value is wrong

## Go straight to

- use: one vector for each call: **D** (`ggmlvk-010`). Gain over A 1.41-477x, B 1.39-474x, C 1.51-2.4x, E 4.1-671x.
  - If the caller cannot say that it is a Hadamard matrix: **A**. Gain over B 0.97-1.08x, E 1.30-3.6x.
- use: a batch of vectors for each call: **D** (`ggmlvk-010`). Gain over A 1.97-302x, B 1.44-473x, C 1.78-3.2x, E 1.02-26x.
  - If the caller cannot say that it is a Hadamard matrix: **E** (`ggmlvk-010`). Gain over A 1.93-16x, B 1.41-20x.
- Anything else: **E** (`ggmlvk-010`), the best over all measured cases without special needs. Gain over A 0.27-16x. Slower than A in "n = 16, 1 vector" (compiled for plain x86-64).

## Notes

- See the path `outputs-that-are-signed-sums` if the signs are fixed when the program is written and there are few outputs.
- For one vector the test of E costs more than the product that it saves. Test a matrix once when it is loaded, keep the answer beside it, and use D.
- B reads the matrix by rows, which is right only because this matrix is its own mirror image. For others the columns must lie side by side.
- The length must be a power of two and the order of the rows the natural one. Other orders need their outputs put in place afterwards.
- Not exactly the same result: within rounding: the fast versions add in another order.
