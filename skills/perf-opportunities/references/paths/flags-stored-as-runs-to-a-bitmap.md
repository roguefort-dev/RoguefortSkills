# Flags stored as runs to a bitmap

Problem: Turn flags that are stored as runs and packed groups into a bitmap.

Search words: rle, parquet, null bitmap, definition level, run-length

## Versions

- **A**: each flag becomes a 16-bit number in a list, one after the other; then the list is packed into bits
- **B** `ffmpeg-092`: whole runs are filled into the list of numbers, then it is packed
- **C** `duckdb-074`: the list is written eight numbers at a time, also past the end of a run, then it is packed
- **D**: no list; each flag is set in the bitmap one after the other
- **E** `arrow-169`: runs fill ranges of the bitmap and packed groups are copied into it, byte by byte
- **F** `arrow-169` + `zlibng-025`: the same, but the output is brought to a byte border first
- **G** `arrow-169` + `duckdb-101`: runs and packed groups go into the bitmap as 64-bit words
- **H** `arrow-169` + `duckdb-101`: runs fill bytes, packed groups are copied as words

## Go straight to

- shape: runs of up to about 60 flags: **G** (`arrow-169` + `duckdb-101`). Gain over A 5.8-30x, B 1.59-6.5x, C 1.47-9.8x, D 3.5-24x, E 1.51-3.9x, F 1.20-2.2x, H 0.97-2.2x.
- shape: runs of thousands of flags: **H** (`arrow-169` + `duckdb-101`). Gain over A 193-296x, B 8.3-75x, C 14-120x, D 77-117x, E 0.88-2.6x, F 0.95-1.35x, G 4.5-6.7x. Slower than E in "4096 flags, runs of 2000, 0% packed" (compiled with AVX-512).
- Anything else: **H** (`arrow-169` + `duckdb-101`), the best over all measured cases without special needs. Gain over A 2.8-296x.

## Notes

- See the path `presence-runs-of-a-column` for the way back.
- See the path `repeats-of-the-last-value-decoded` if the runs repeat whole values, not flags.
- C writes past the end of its list, and E, G and H write past the last byte of the bitmap: keep room for 8 numbers or 8 bytes more. G and H also read up to 8 bytes past the end of the packed groups.
