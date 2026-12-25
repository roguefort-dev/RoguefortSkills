# Decode short runs

Problem: Decode many short runs of wanted rows out of a packed column.

Search words: parquet, page, rle, bit packing, selection

## Versions

- **A**: the decoder is called once for each run
- **B** `clickhouse-113`: runs with a gap of up to 4 rows are decoded as one, then the rows of the gap are removed
- **C** `clickhouse-113`: the same for gaps of up to 16 rows
- **D** `clickhouse-113`: the same for gaps of up to 32 rows
- **E** `duckdb-073`: all rows are decoded into a second buffer, then the wanted ones are copied

## Go straight to

- shape: values of different length, so that each call has to look for its first value: **C** (`clickhouse-113`). Gain over A 0.97-2.4x, B 0.91-1.15x, D 0.97-1.28x, E 0.95-12x.
- shape: values of a fixed width, so that a call can start anywhere: **A**. Gain over B 0.83-1.79x, C 0.76-2.4x, D 0.71-2.4x, E 0.77-15x. Slower than B in "byte swap, runs of 2, gaps of 2" (compiled with AVX-512), C in "byte swap, runs of 1, gaps of 9" (compiled with AVX-512), D in "byte swap, runs of 1, gaps of 9" (compiled with AVX-512), E in "byte swap, runs of 8, gaps of 2" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Most of the gain with values of different length comes from gaps of about two rows. With wide gaps and short runs all rows (E) are many times slower.
- Decoding a gap must be harmless: no error for a bad value that nobody asked for.
- B, C and D need runs that are sorted and do not overlap.
