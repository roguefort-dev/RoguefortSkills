# Append to rows of a packed table

Problem: Items arrive for rows in any order; collect them by row, then read the table row by row.

Search words: csr, sparse matrix, counting sort, scatter

## Versions

- **A**: all rows packed in one array; each append moves everything behind the row
- **B**: a growing list of its own for each row
- **C** `eigen-098`: one array with spare room at the end of each row; when a row is full, all rows move to twice their size
- **D** `eigen-098`: the same, but packed again before the reading
- **E** `eigen-098`: one array in which every row starts with room for twice the average. Not if the average length of a row is not known at the start. Takes more memory.
- **F** `meshopt-078`: items counted for each row, counts turned into start places, each item put into its place. Not if items still arrive after the first reading.

## Go straight to

- shape: rows of about the same length: **F** (`meshopt-078`). Gain over A 4.8-95x, B 1.91-10x, C 2.1-30x, D 2.0-31x, E 1.15-4.3x.
  - If items still arrive after the first reading: **E** (`eigen-098`). Gain over A 3.5-46x, B 1.18-3.8x, C 1.64-7.7x, D 1.62-7.9x.
    - If the average length of a row is not known at the start: **B**. Gain over A 1.66-21x, C 0.69-5.4x, D 0.72-5.4x. Slower than C in "100 rows of 10, 1 readings" (compiled for plain x86-64), D in "100 rows of 10, 1 readings" (compiled for plain x86-64).
- shape: a few rows get about half of all items: **F** (`meshopt-078`). Gain over A 127-313x, B 1.63-5.6x, C 4.2-22x, D 4.5-22x, E 2.8-7.3x.
  - If items still arrive after the first reading: **B**. Gain over A 45-58x, C 1.49-6.7x, D 1.59-6.8x, E 0.99-2.3x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.66-58x.
