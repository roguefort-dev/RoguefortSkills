# Present values appended to an output

Problem: Append the present values of a column with gaps to an output, one behind the other.

Search words: null bitmap, compact, compress store, set bits, parquet

## Versions

- **A**: a temporary array filled with a test for each row, then copied to the output
- **B** `duckdb-095`: the same, but each value is written and the count grows by the bit, without a branch
- **C**: each run of present values is appended with a test for room
- **D** `duckdb-084` + `ffmpeg-269`: the ones are counted and the room is made once; runs are copied straight to the output
- **E** `duckdb-084` + `ffmpeg-269` + `croaring-051`: the same, and the runs are found with an add and a subtract on each word
- **F** `duckdb-084` + `ffmpeg-269` + `polars-116`: room once; full words are copied, other words walk their set bits
- **G** `duckdb-084` + `ffmpeg-269` + `duckdb-095`: room once; each value is written, and the place moves on by the bit
- **H** `duckdb-084` + `ffmpeg-269` + `duckdb-095` + `polars-116`: room once; full words are copied, other words write each value without a branch
- **I** `duckdb-084` + `ffmpeg-269` + `croaring-034`: room once; a table gives the places of the ones for each byte of the bitmap

## Go straight to

- hits: 99% of the values or more are present, or the gaps come in runs: **E** (`duckdb-084` + `ffmpeg-269` + `croaring-051`). Gain over A 3.8-27x, B 2.6-26x, C 1.00-1.51x, D 0.88-1.41x, F 0.86-2.0x, G 1.46-16x, H 0.85-2.2x, I 1.16-14x. Slower than D in "65536 rows, missing: none" (compiled for plain x86-64), F in "65536 rows, missing: none" (compiled for plain x86-64), H in "65536 rows, missing: none" (compiled for plain x86-64).
- hits: half of the values are missing, or nearly all: **F** (`duckdb-084` + `ffmpeg-269` + `polars-116`). Gain over A 9.5-131x, B 1.87-125x, C 1.84-10x, D 1.85-9.8x, E 1.47-5.6x, G 1.35-35x, H 1.37-16x, I 1.03-29x.
- Anything else: **F** (`duckdb-084` + `ffmpeg-269` + `polars-116`), the best over all measured cases without special needs. Gain over A 2.6-131x.

## Notes

- See the path `positions-of-matching-slots` if the numbers of the rows are wanted and not the values.
- See the path `page-with-levels-and-codes` if the values are first decoded from a page.
- G, H and I write past the last value: keep room for a few values more.
- The bits behind the last row must be zero, or D to I count too many values.
