# Numbers from a range for selected rows

Problem: Turn the values of the selected rows into small numbers, add them to an output, and report a selected value outside of the allowed range.

Search words: dictionary encoding, frame of reference, encode

## Versions

- **A**: one row at a time, with a branch for "selected" and one for "outside"
- **B** `duckdb-095`: one row at a time without a branch: the number is masked with the selection bit
- **C** `polars-116`: the set bits of the selection are visited word by word, and a full word is done as a plain loop
- **D** `duckdb-058`: a list of the selected rows is made first, then a loop over the list
- **E** `velox-108`: all 64 rows of a word are computed if any is selected; a value outside is looked at again only then. Not if the outputs of the rows that are not selected must stay as they are.
- **F** `velox-108`: 4 rows at a time in a vector, all computed if any is selected. Needs AVX2. Not if the outputs of the rows that are not selected must stay as they are.
- **G** `velox-108`: 8 rows at a time in a vector, all computed if any is selected. Needs AVX2. Not if the outputs of the rows that are not selected must stay as they are.

## Go straight to

- hits: about 1 row in 100 is selected: **C** (`polars-116`). Gain over A 5.3-31x, B 2.8-48x, D 1.08-1.36x, E 1.64-5.7x, F 1.78-2.3x, G 1.67-2.1x.
- hits: about 1 row in 10 is selected:
  - Compiled for plain x86-64: **C** (`polars-116`). Gain over A 5.7-6.0x, B 4.2-8.2x, D 1.59-1.73x, E 1.12-2.1x, F 1.68-3.0x, G 1.11-1.72x.
  - Compiled with AVX-512 allowed: **E** (`velox-108`). Gain over A 5.8-8.6x, B 1.82-2.3x, C 1.56-1.70x, D 2.6-2.7x, F 2.8-5.1x, G 1.71-2.9x.
    - If the outputs of the rows that are not selected must stay as they are: **C** (`polars-116`). Gain over A 3.7-5.0x, B 1.07-1.48x, D 1.58-1.65x.
- hits: half of the rows to nearly all are selected; shape: the other rows hold allowed values too:
  - Compiled for plain x86-64: **G** (`velox-108`). Gain over A 3.4-17x, B 3.4-15x, C 1.85-9.3x, D 4.4-18x, E 1.35-2.7x, F 1.24-1.88x.
    - On a processor without AVX2: **E** (`velox-108`). Gain over A 2.5-12x, B 2.6-5.5x, C 1.37-3.8x, D 3.3-7.5x.
      - If the outputs of the rows that are not selected must stay as they are: **C** (`polars-116`). Gain over A 1.06-6.4x, B 0.95-3.5x, D 1.83-3.8x.
  - Compiled with AVX-512 allowed: **E** (`velox-108`). Gain over A 4.3-19x, B 1.44-3.2x, C 2.3-9.2x, D 5.1-18x, F 1.58-2.6x, G 1.24-1.59x.
    - If the outputs of the rows that are not selected must stay as they are: **B** (`duckdb-095`). Gain over A 3.0-13x, C 1.21-4.3x, D 3.4-8.6x.
- hits: all rows are selected:
  - Compiled for plain x86-64: **G** (`velox-108`). Gain over A 4.1-9.2x, B 4.0-8.9x, C 1.38-2.2x, D 8.3-19x, E 1.42-2.2x, F 1.18-1.70x.
    - On a processor without AVX2: **C** (`polars-116`). Gain over A 3.0-4.2x, B 2.9-4.1x, D 6.0-8.5x, E 1.02-1.03x.
  - Compiled with AVX-512 allowed: **C** (`polars-116`). Gain over A 4.5-11x, B 1.43-2.1x, D 8.4-20x, E 0.90-0.94x, F 1.50-2.2x, G 1.21-1.37x.
- hits: half of the rows are selected; shape: the other rows often hold values outside: **G** (`velox-108`). Gain over A 2.9-18x, B 1.02-14x, C 1.65-5.2x, D 3.9-15x, E 1.01-6.9x, F 1.29-2.2x.
  - On a processor without AVX2: **C** (`polars-116`). Gain over A 1.81-6.4x, B 1.52-3.6x, D 1.83-3.8x, E 0.97-1.32x.
- Anything else: **C** (`polars-116`), the best over all measured cases without special needs. Gain over A 1.06-31x.

## Notes

- If a value is outside, the versions stop at different rows, so the output is of no use then.
- The arithmetic must be harmless for any value: it wraps around here. A division would need care.
