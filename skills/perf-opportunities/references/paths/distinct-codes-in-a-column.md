# Distinct codes in a column

Problem: Count how many of the codes of a dictionary occur in a column.

Search words: cardinality, dense

## Versions

- **A**: all codes go into a hash set
- **B** `re2-002`: the same, but the loop ends when the set holds as many codes as the dictionary has
- **C** `duckdb-001`: an array with one byte for each code; every row sets its byte, the bytes are counted at the end
- **D** `duckdb-001`: the same with one bit for each code
- **E** `duckdb-001` + `croaring-025`: bytes, new ones are counted without a branch; after each 1,024 rows the loop ends if all are set
- **F** `duckdb-001` + `croaring-025`: bytes, each row tests its byte; the loop ends at the last new code

## Go straight to

- hits: all codes occur soon; size: up to 1,000 codes: **F** (`duckdb-001` + `croaring-025`). Gain over A 1199-78291x, B 3.0-21x, C 432-24835x, D 612-48768x, E 1.16-14x.
- hits: one code never occurs, or only at the end; size: up to 1,000 codes: **C** (`duckdb-001`). Gain over A 2.9-3.2x, B 2.9-3.2x, D 1.44-2.1x, E 1.85-2.2x, F 1.34-1.48x.
- hits: all codes occur; size: about 100,000 codes: **E** (`duckdb-001` + `croaring-025`). Gain over A 48-53x, B 16-17x, C 2.4-2.6x, D 2.2-3.1x, F 1.41-1.51x.
- hits: one code never occurs, or only at the end; size: about 100,000 codes: **C** (`duckdb-001`). Gain over A 20-21x, B 20-21x, D 0.95-1.18x, E 1.29-1.41x, F 1.23-1.29x.
- size: a million codes or more: **D** (`duckdb-001`). Gain over A 19-27x, B 17-27x, C 1.01-1.36x, E 1.28-1.79x, F 2.4-3.6x.
- Anything else: **F** (`duckdb-001` + `croaring-025`), the best over all measured cases without special needs. Gain over A 2.1-78291x.

## Notes

- Every code must be below the size of the dictionary: C to F write to the place of the code.
- B, E and F do not read the rest of the column, so a wrong code there stays unseen.
