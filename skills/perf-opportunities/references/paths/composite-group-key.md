# Composite group key

Problem: Number the groups of rows that are equal in a number and a text column; all rows are in memory and stay there.

## Versions

- **A** `duckdb-005`: a byte string for each row that sorts like the columns (number with the highest byte first, text with an end mark)
- **B** `seastar-008`: a byte string for each row: the number as it is, the length and the text
- **C** `polars-022`: a key of fixed size: the number and a 128-bit hash of the text. Not if someone may choose the texts in order to make two hashes equal.
- **D**: no key: one hash over all columns, on a match the columns themselves are compared

## Go straight to

- size: about 1,000 rows: **D**. Gain over A 1.03-4.1x, B 1.11-3.3x, C 1.09-1.86x.
- size: 50,000 rows or more: **C** (`polars-022`). Gain over A 1.26-3.0x, B 1.11-2.5x, D 0.92-1.58x.
  - If someone may choose the texts in order to make two hashes equal: **D**. Gain over A 1.20-2.7x, B 0.97-2.2x.
- Anything else: **D**, the best over all measured cases without special needs.

## Notes

- See the path `group-numbers-of-mixed-columns` if the rows come in batches that are not kept.
- Take A only if the keys are also sorted. A hash with a secret start value makes C safe against chosen texts.
- Not exactly the same result: within an accident that does not happen by chance: C takes two texts with the same 128-bit hash as equal.
