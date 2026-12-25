# Radix sort row numbers

Problem: Sort row numbers by a 32-bit key.

Search words: argsort, radix sort, counting sort, indirect, permutation

## Versions

- **A**: key and row in one 64-bit number, sorted by the library
- **B** `tigerbeetle-005`: a radix sort of these numbers, four passes of 8 bits; the rows are copied out afterwards
- **C** `tigerbeetle-005` + `clickhouse-013`: the same; the last pass writes the row numbers straight to the result
- **D** `tigerbeetle-005`: three passes of 11 bits; the rows are copied out afterwards
- **E** `tigerbeetle-005` + `clickhouse-013`: three passes of 11 bits, and the last one writes the row numbers to the result

## Go straight to

- size: 5,000 to 200,000 rows: **D** (`tigerbeetle-005`). Gain over A 1.77-2.8x, B 1.14-1.44x, C 1.09-1.39x, E 0.95-0.97x.
- size: about 4 million rows: **B** (`tigerbeetle-005`). Gain over A 1.96-2.2x, C 0.95-0.96x, D 1.12-1.28x, E 1.22-1.42x.
- Anything else: **D** (`tigerbeetle-005`), the best over all measured cases without special needs. Gain over A 1.74-2.8x.

## Notes

- See the path `one-pass-of-a-byte-sort` if the time of a single pass matters.
- See the path `row-numbers-in-key-order` if the passes of 8 bits are settled, and it is open what they carry.
- See the path `sort-wide-records` if whole records are put in order, not only their numbers.
- See the path `sort-wide-records-in-place` if whole records must be moved within their own array.
- Rows with equal keys stay in their order in all versions; A gets that from the row number in the lower half.
- B to E need a second array of the same size while they run, and tables of counters for each pass.
- Signed keys need their top bit turned round first; floats need more.
- The gain of a last pass that writes the result is small: C and E are never more than a few hundredths faster than B and D.
- Only keys in no order were measured. If the keys often come sorted, time A as well: a sort of the library can notice that.
