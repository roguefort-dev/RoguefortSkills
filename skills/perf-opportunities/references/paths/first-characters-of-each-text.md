# First characters of each text

Problem: Take the first n characters of every UTF-8 text of a column.

Search words: substring, code point, truncate

## Versions

- **A**: the text is decoded to a list of characters, n are taken and encoded again
- **B**: all first bytes of characters in the text are looked at, up to its end
- **C** `datafusion-044`: a walk from character to character that stops at the wanted one
- **D** `duckdb-105`: the whole text is tested for ASCII; if it is, the first n bytes are taken
- **E** `duckdb-105` + `datafusion-044`: only the first n bytes are tested for ASCII, else the walk
- **F** `polars-072`: characters are counted eight bytes at a time, up to the wanted one
- **G** `h2o-039` + `duckdb-105` + `datafusion-044`: the first n bytes are tested, and the result is a place and a length in the old column. Not if the result must be a column with bytes of its own.

## Go straight to

- shape: only ASCII: **G** (`h2o-039` + `duckdb-105` + `datafusion-044`). Gain over A 67-704x, B 3.8-429x, C 2.1-11x, D 1.89-11x, E 1.52-2.3x, F 2.1-3.5x.
  - If the result must be a column with bytes of its own: **E** (`duckdb-105` + `datafusion-044`). Gain over A 32-403x, B 1.88-232x, C 1.05-5.9x, D 1.24-6.3x, F 1.05-1.97x.
- shape: a few other characters; use: about the first 5: **G** (`h2o-039` + `duckdb-105` + `datafusion-044`). Gain over A 64-766x, B 4.0-396x, C 2.1-2.5x, D 3.3-9.6x, E 1.71-2.2x, F 1.93-3.0x.
  - If the result must be a column with bytes of its own: **E** (`duckdb-105` + `datafusion-044`). Gain over A 31-353x, B 1.87-196x, C 1.08-1.26x, D 1.61-5.6x, F 0.94-1.61x.
- shape: a few other characters; use: about the first 50: **F** (`polars-072`). Gain over A 27-169x, B 5.1-88x, C 2.4-3.1x, D 3.8-5.6x, E 1.37-2.5x, G 1.20-2.3x.
- shape: nearly only characters outside of ASCII: **F** (`polars-072`). Gain over A 9.5-609x, B 0.83-163x, C 1.09-5.2x, D 1.75-6.1x, E 1.20-5.2x, G 0.92-5.1x. Slower than B in "first 5 of about 12 bytes, only other characters" (compiled with AVX-512).
- Anything else: **F** (`polars-072`), the best over all measured cases without special needs. Gain over A 9.5-609x.

## Notes

- If n is not below the length in bytes, the whole text is the result and no test is needed.
