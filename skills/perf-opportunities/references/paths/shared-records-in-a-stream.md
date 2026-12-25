# Shared records in a stream

Problem: A stream names records by number and holds each record itself behind its first use; the reader has to find the records it already knows.

Search words: object table, serialize, back-reference

## Versions

- **A**: the stream holds the numbers of the writer; the reader keeps its records in a hash table
- **B** `duckdb-001`: the same stream; the reader keeps an array over all numbers. Not if a number in the stream can be very large: the array is as long as the largest number.
- **C** `v8-154`: the writer numbers the records in the order in which they first appear; the reader appends each new one to a list. Not if writer and reader cannot both change to a new format.
- **D** `v8-154`: the same, and the list has room for 256 records from the start. Not if writer and reader cannot both change to a new format.

## Go straight to

- shape: the numbers of the writer are small and dense: **D** (`v8-154`). Gain over A 1.37-4.1x, B 0.85-1.59x, C 0.92-1.13x. Slower than B in "100,000 uses, 100 times each, dense numbers" (compiled for plain x86-64).
  - If writer and reader cannot both change to a new format: **B** (`duckdb-001`). Gain over A 1.45-2.6x.
    - If a number in the stream can be very large: the array is as long as the largest number: **A**.
- shape: the numbers are scattered up to a million; size: 100 uses: **D** (`v8-154`). Gain over A 2.5-3.9x, B 39-177x, C 0.92-1.14x.
  - If writer and reader cannot both change to a new format: **A**. Gain over B 15-60x.
- shape: the numbers are scattered up to a million; size: 100,000 uses: **C** (`v8-154`). Gain over A 1.53-4.1x, B 1.42-3.3x, D 1.00-1.04x.
  - If writer and reader cannot both change to a new format: **A**. Gain over B 0.80-1.48x. Slower than B in "100,000 uses, 1.1 times each, scattered numbers" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- C and D: a number in the stream that no record has yet must be refused, and B must refuse numbers above its limit before it makes the array longer.
- The writer of C and D needs a table of its own that gives each record its place.
