# Join constant and column texts

Problem: Build a text for each row from constant pieces and the texts of columns.

Search words: concat, concatenate, string builder

## Versions

- **A**: an empty text for each row, to which one part after the other is appended
- **B** `envoy-083`: neighbouring constants are joined before the first row
- **C** `envoy-150`: the size of the row is added up first, so that its text is allocated once
- **D**: all rows go into one buffer that grows, with an array of places. Needs a storage order of its own.
- **E** `duckdb-084` + `croaring-002`: the sizes of all rows are added up, then one allocation for all. Needs a storage order of its own.
- **F** `envoy-083` + `duckdb-084` + `croaring-002`: constants joined before, and one allocation for all. Needs a storage order of its own.
- **G** `envoy-083` + `duckdb-084` + `croaring-002` + `velox-080`: the same, and parts of up to 16 bytes are copied as 16 bytes. Needs a storage order of its own. Not if 16 bytes behind each piece cannot be read, or behind the output cannot be written.

## Go straight to

- size: texts of up to about 12 bytes: **G** (`envoy-083` + `duckdb-084` + `croaring-002` + `velox-080`). Gain over A 10-20x, B 10-18x, C 4.8-11x, D 3.1-5.7x, E 2.6-5.3x, F 2.6-4.1x.
  - If the storage order is given: **C** (`envoy-150`). Gain over A 1.71-2.4x, B 1.63-2.8x.
- size: texts of 50 to 200 bytes; shape: several constants stand next to each other: **F** (`envoy-083` + `duckdb-084` + `croaring-002`). Gain over A 4.6-6.6x, B 4.2-6.1x, C 2.6-3.1x, D 1.72-3.6x, E 1.20-1.44x, G 0.99-1.03x.
  - If the storage order is given: **C** (`envoy-150`). Gain over A 1.79-2.4x, B 1.65-2.1x.
- size: texts of 50 to 200 bytes; shape: no two constants stand next to each other: **E** (`duckdb-084` + `croaring-002`). Gain over A 4.8-6.5x, B 4.6-6.4x, C 1.73-3.3x, D 1.19-5.8x, F 0.99-1.01x, G 0.98-1.04x.
  - If the storage order is given: **C** (`envoy-150`). Gain over A 1.97-3.4x, B 1.89-3.4x.
- Anything else: **C** (`envoy-150`), the best over all measured cases without special needs. Gain over A 1.71-3.4x.

## Notes

- The places are numbers of 32 bits, so one buffer holds less than 4 GB.
