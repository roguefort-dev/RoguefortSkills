# Output with gaps

Problem: Add the product of a matrix stored by columns and a vector to an output whose items lie a fixed step apart in memory.

Search words: gemv, axpy, matrix vector, scratch

## Versions

- **A**: straight into the output, one column after the other
- **B** `eigen-008`: straight into the output, four columns per pass
- **C**: one result after the other, a sum in a register that steps across the columns
- **D** `openblas-058`: strips of 256 results are built in a small dense buffer, one column at a time, and then added to the output
- **E** `openblas-058` + `eigen-008`: the same with four columns per pass
- **F** `openblas-058` + `eigen-008`: the same with strips of 2,048 results
- **G** `fftw-027`: the whole output is copied to a dense buffer, changed there, and copied back
- **H** `fftw-027` + `eigen-008`: the same with four columns per pass

## Go straight to

- shape: the output has no gaps; size: one column: **A**. Gain over B 0.85-1.09x, C 4.3-17x, D 3.0-8.7x, E 3.3-13x, F 4.2-8.8x, G 5.0-19x, H 6.4-19x. Slower than B in "1024 rows, 1 columns, step 1" (compiled for plain x86-64).
- shape: the output has no gaps; size: 8 columns or more: **B** (`eigen-008`). Gain over A 1.21-2.0x, C 5.7-130x, D 1.29-3.2x, E 1.11-3.8x, F 1.09-2.8x, G 1.56-5.0x, H 1.23-4.7x.
- shape: the output has gaps; size: one column: **A**. Gain over B 1.00-1.12x, C 1.15-2.1x, D 0.74-1.36x, E 1.09-1.48x, F 0.73-1.87x, G 1.51-2.5x, H 1.54-3.2x. Slower than D in "1024 rows, 1 columns, step 2" (compiled with AVX-512), F in "16384 rows, 1 columns, step 2" (compiled with AVX-512).
- shape: the output has gaps; size: 8 columns or more: **F** (`openblas-058` + `eigen-008`). Gain over A 2.7-13x, B 1.52-5.3x, C 2.8-112x, D 0.96-1.69x, E 0.82-1.34x, G 1.32-2.1x, H 1.05-1.75x. Slower than E in "16384 rows, 8 columns, step 2" (compiled for plain x86-64).
- Anything else: **D** (`openblas-058`), the best over all measured cases without special needs. Gain over A 0.11-11x. Slower than A in "1024 rows, 1 columns, step 1" (compiled with AVX-512).

## Notes

- See the path `matrix-by-one-vector` if the matrix is stored by rows.
- See the path `matrix-by-columns-times-one-vector` if the items of the output lie side by side.
- Write a loop of its own for step 1, so that the compiler can use vectors in A and B.
- With one column A and B run the same steps, and so do E and F with up to 256 rows. They still got different times, so a small lead of one over the other says nothing there.
- Not exactly the same result: within rounding, since the numbers are added in another order.
