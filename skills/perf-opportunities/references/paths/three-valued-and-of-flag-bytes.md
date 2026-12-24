# Three valued and of flag bytes

Problem: Several conditions, each true, false or missing for a row, are joined by "and"; their values lie in one byte for each row.

## Versions

- **A**: row by row with a branch; only the rows that are still undecided are asked for the next condition
- **B** `eigen-082`: the bytes of 8 rows are read as one word and joined together
- **C** `duckdb-095`: a loop without a branch over the bytes, which the compiler turns into vectors
- **D** `duckdb-101` + `meshopt-050`: first each 8 bytes are packed to 8 bits with a multiplication, then whole words are joined. Not if the answer has to be bytes.
- **E** `duckdb-101`: first 32 bytes are packed to 32 bits with one instruction, then whole words are joined. Not if the answer has to be bytes. Needs AVX2.

## Go straight to

- size: any: **E** (`duckdb-101`). Gain over A 3.0-132x, B 0.62-6.0x, C 0.62-4.5x, D 0.37-3.5x. Slower than B in "bytes, 4 conditions, 1048576 rows, 0% missing, 99% true: ns per row" (compiled with AVX-512), C in "bytes, 4 conditions, 1048576 rows, 0% missing, 99% true: ns per row" (compiled with AVX-512), D in "bytes, 4 conditions, 1048576 rows, 0% missing, 99% true: ns per row" (compiled with AVX-512).
  - If the answer has to be bytes: **C** (`duckdb-095`). Gain over A 4.8-79x, B 0.99-3.1x.

## Notes

- See the path `three-valued-and-of-conditions` if the values lie in bitmaps.
- The bytes must hold only 0 or 1.
- Not exactly the same result: within the form of the answer: A, B and C give bytes, D and E a bitmap.
