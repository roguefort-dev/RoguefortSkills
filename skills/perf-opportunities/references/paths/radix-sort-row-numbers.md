# Radix sort row numbers

Problem: Sort row numbers by a 32-bit or 64-bit key.

Search words: argsort, radix sort, counting sort, indirect, permutation

## Versions

- **A**: key and row in one record, sorted by the library
- **B** `tigerbeetle-005`: a radix sort of these records, 8 bits in each pass; the rows are copied out afterwards
- **C** `tigerbeetle-005` + `clickhouse-013`: the same; the last pass writes the row numbers straight to the result
- **D** `tigerbeetle-005` + `clickhouse-013`: the same, and the first pass reads the keys from their column
- **E** `tigerbeetle-005`: 11 bits in each pass; the rows are copied out afterwards
- **F** `tigerbeetle-005` + `clickhouse-013`: 11 bits in each pass, and the last one writes the row numbers to the result
- **G** `tigerbeetle-005` + `clickhouse-013`: the same, and the first pass reads the keys from their column
- **H**: only row numbers are moved, 8 bits in each pass; each pass reads the key of its row from the column, and the result is copied back
- **I**: the same, but the two lists change places after each pass
- **J** `tigerbeetle-005`: only row numbers are moved, 11 bits in each pass
- **K** `meshopt-081`: only row numbers are moved, 8 bits in each pass; before each pass the digit of every key is copied to an array of bytes

## Go straight to

- size: about 1,000 rows: **I**. Gain over A 1.45-2.3x, B 0.92-1.21x, C 0.90-1.17x, D 0.93-1.12x, E 0.91-1.43x, F 0.90-1.39x, G 0.88-1.34x, H 1.05-1.08x, J 0.89-1.23x, K 1.01-1.16x. Slower than F in "1000 rows, 32-bit keys rising with noise" (compiled with AVX-512), G in "1000 rows, 32-bit keys rising with noise" (compiled with AVX-512), J in "1000 rows, 32-bit keys rising with noise" (compiled with AVX-512).
- size: 5,000 to 1 million rows: **E** (`tigerbeetle-005`). Gain over A 1.97-4.0x, B 0.98-1.50x, C 0.86-1.37x, D 0.83-1.33x, F 0.91-1.00x, G 0.88-0.98x, H 1.08-2.3x, I 0.99-2.2x, J 0.88-1.45x, K 0.91-1.73x. Slower than C in "1000000 rows, 64-bit keys" (compiled for plain x86-64), D in "1000000 rows, 64-bit keys" (compiled for plain x86-64), G in "1000000 rows, 64-bit keys" (compiled with AVX-512), J in "5000 rows, 64-bit keys" (compiled with AVX-512).
- size: 4 million rows or more: **D** (`tigerbeetle-005` + `clickhouse-013`). Gain over A 2.2-3.3x, B 1.14-1.27x, C 1.07-1.13x, E 1.51-1.69x, F 1.44-1.88x, G 1.33-1.76x, H 2.3-4.1x, I 2.1-3.7x, J 1.72-3.1x, K 1.79-2.3x.
- Anything else: **E** (`tigerbeetle-005`), the best over all measured cases without special needs. Gain over A 1.45-4.0x.

## Notes

- See the path `order-of-float-keys` if the keys are floats.
- See the path `one-pass-of-a-byte-sort` if the time of a single pass matters.
- See the path `sort-wide-records` if whole records are put in order, not only their numbers.
- See the path `sort-wide-records-in-place` if whole records must be moved within their own array.
- Rows with equal keys stay in their order in all versions; A gets that from the row number in the record.
- B to G need two arrays of records while they run, H to J two lists of row numbers, and K one byte more for each row. All but A need tables of counters for each pass.
- E, F and G lie close together. The first pass that reads the column was ahead in nearly all sizes.
- In I to K the two lists change places after each pass. Count the passes of your key first, and let the first pass write to the list from which the last one ends in the result; else a copy is needed at the end.
- Passes of 11 bits need more counters and write to more places at once. That pays while the records fit in the cache; with millions of rows it costs more than the passes it saves.
- H to K read the column in the order of the rows so far. With millions of rows nearly each read misses the cache.
- Signed keys need their top bit turned round first.
- Keys that are sorted already were not measured. If yours often are, time A as well: a sort of the library can notice that.
