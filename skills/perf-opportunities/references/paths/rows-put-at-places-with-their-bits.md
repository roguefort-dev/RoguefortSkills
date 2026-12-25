# Rows put at places with their bits

Problem: Copy the items of a column, some of which are missing, to other places, each with the bit that says whether it is there.

Search words: null bitmap, validity bitmap, scatter, bit writer

## Versions

- **A**: a branch tests the bit; the item is copied only if it is there, and the new bit is set or cleared
- **B** `duckdb-095`: the same branch, but the bit is written with one expression for both cases
- **C** `polars-071`: the item is always copied; a branch sets or clears the bit
- **D** `polars-071` + `duckdb-095`: the item is always copied, and the bit is written with one expression, without a branch
- **E** `polars-071` + `duckdb-095`: the same, but the bit is cleared first and then set with an OR
- **F** `polars-071` + `duckdb-095`: all items in one loop, all bits in a second one
- **G** `polars-071` + `duckdb-095`: the new bitmap is emptied first; then each item is copied, and its bit set with an OR. Not if the batch does not write all rows of the bitmap.

## Go straight to

- rate: half of the items are missing at random; size: items of 4 bytes, or a column that fits in the cache: **G** (`polars-071` + `duckdb-095`). Gain over A 2.2-3.7x, B 2.2-3.8x, C 2.4-3.7x, D 1.01-1.28x, E 1.00-1.27x, F 1.21-1.64x.
  - If the batch does not write all rows of the bitmap: **E** (`polars-071` + `duckdb-095`). Gain over A 2.1-2.9x, B 2.1-3.0x, C 2.2-3.0x, D 0.99-1.05x, F 1.15-1.44x.
- rate: half of the items are missing at random; size: items of 32 bytes in a column larger than the cache: **A**. Gain over B 0.99-1.00x, C 1.34-1.36x, D 1.32-1.40x, E 1.33-1.41x, F 1.14-1.15x, G 1.30-1.33x.
- rate: none, few or nearly all are missing, or they are missing in long runs: **A**. Gain over B 0.99-1.02x, C 0.95-1.81x, D 1.04-1.89x, E 1.02-1.90x, F 0.87-2.7x, G 0.85-1.75x. Slower than F in "32 bytes, 2097152 rows, missing: none" (compiled with AVX-512), G in "4 bytes, 4096 rows, missing: 1%" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `two-columns-with-missing-values` if two columns are joined by an operation and the rows stay in place.
- See the path `column-built-value-by-value` if the values are appended one behind the other.
- See the path `results-with-few-missing-values` if each result is computed and stays in its row.
- C to G also copy what lies in the place of a missing item. It must be readable memory, and it must not be a secret or a value that has to be freed.
- Two threads must not write bits of the same byte at once, in no version.
- Not exactly the same result: within what a reader of the column can see: the bytes of a missing item may differ.
