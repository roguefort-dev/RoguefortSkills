# Row numbers in key order

Problem: Return the numbers of the rows in the order of their keys, with a radix sort of 8 bits for each pass.

Search words: argsort, counting sort, permutation

## Versions

- **A**: records of key and row number go through all passes; then the row numbers are copied out
- **B** `clickhouse-013`: the last pass writes only the row numbers, straight into the result
- **C** `clickhouse-013`: the same, and the first pass reads the keys from their column
- **D**: only row numbers are moved, and each pass reads the key of its row from the column; after each pass the result is copied back
- **E**: the same, but the two lists change places after each pass
- **F** `meshopt-081`: as E, but before each pass the digit of every key is copied to an array of bytes

## Go straight to

- size: about 1,000 rows: **E**. Gain over A 1.10-1.29x, B 1.06-1.26x, C 1.01-1.21x, D 1.01-1.09x, F 1.04-1.18x.
- size: 30,000 rows or more: **C** (`clickhouse-013`). Gain over A 1.09-1.25x, B 1.01-1.11x, D 1.09-4.1x, E 1.04-4.3x, F 1.07-2.2x.
- Anything else: **C** (`clickhouse-013`), the best over all measured cases without special needs. Gain over A 1.07-1.25x.

## Notes

- See the path `radix-sort-row-numbers` if the number of bits in a pass is open, or the library sorts now.
- A to C need two buffers of records, D to F one list of row numbers, and F one byte more for each row.
- E and F need an even number of passes, as with keys of 32 or 64 bits, or the result ends in the wrong list.
- The keys are whole numbers without a sign. Change the top bit of signed ones first.
