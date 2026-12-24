# Text column in one piece

Problem: An operation on every text of a column that lies in one block of bytes with a list of borders.

## Versions

- **A**: each text cut out and changed with a table
- **B** `abseil-084`: each text cut out, letters changed with a range test
- **C** `polars-077`: all bytes of the block changed at once with a table
- **D** `polars-077` + `abseil-084`: all bytes at once with a range test, borders kept
- **E** `polars-077`: the block copied, then changed in place
- **F** `polars-077`: the same with a branch for each letter
- **G**: (length after quoting) quotes counted in each text
- **H** `duckdb-110`: (length after quoting) the whole block asked first for a quote
- **I** `polars-077`: (length after quoting) one running count over the block
- **J**: (UTF-8 test) each text tested
- **K** `polars-032`: (UTF-8 test) the block tested at once, then the borders
- **L** `duckdb-110` + `polars-032`: (UTF-8 test) first asked whether all bytes are below 128

## Go straight to

- change that keeps the length: **D** (`polars-077` + `abseil-084`). Faster than A 5.3-102x, B 1.17-125x, C 5.1-16x, E 1.46-1.82x, F 31-139x.
- quoted length, quotes are rare in the whole block: **H** (`duckdb-110`). Faster than G 3.9-167x, I 1.79-2.7x.
- quoted length, quotes occur: **I** (`polars-077`). Faster than G 1.97-87x, H 1.97-88x.
- UTF-8 test: **L** (`duckdb-110` + `polars-032`). Faster than J 1.01-260x, K 0.98-14x.

## Notes

- A wrong byte ends the test of long texts early when each text is tested on its own (J).
- The range test leaves bytes of 128 and above as they are; check that the table in the code does the same.
