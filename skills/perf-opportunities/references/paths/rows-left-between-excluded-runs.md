# Rows left between excluded runs

Problem: Hand on the ranges of rows that are not excluded; the excluded rows are a bitmap or a sorted list.

Search words: delete vector, tombstone

## Versions

- **A**: one step for each excluded row
- **B** `lucene-036`: at an excluded row the end of its run is searched, and the run is skipped in one step
- **C** `polars-116`: the bitmap is turned around and read word by word; full and empty words are taken as a whole

## Go straight to

- shape: a bitmap; hits: 1% excluded, at random: **A**. Gain over B 1.36x, C 1.00-1.02x.
- shape: a bitmap; hits: 1% excluded, in runs of about 20: **B** (`lucene-036`). Gain over A 3.7-4.1x, C 1.58-1.62x.
- shape: a bitmap; hits: half or more excluded, at random or in runs of about 20: **C** (`polars-116`). Gain over A 4.9-22x, B 1.86-3.0x.
- shape: a bitmap; hits: runs of 1,000 excluded rows or more: **B** (`lucene-036`). Gain over A 4.7-790x, C 1.28-3.4x.
- shape: a sorted list; hits: excluded at random or in runs of about 20: **A**. Gain over B 1.19-4.2x.
- shape: a sorted list; hits: runs of 1,000 excluded rows or more: **B** (`lucene-036`). Gain over A 5.4-1140x.
- Anything else: **B** (`lucene-036`), the best over all measured cases without special needs. Gain over A 0.24-1140x. Slower than A in "1% excluded, each row at random, sorted list" (compiled with AVX-512).

## Notes

- See the path `counts-that-leave-out-listed-parts` if the bytes in the ranges that are left are only counted.
- The end of a run was found word by word in the bitmap, and in the list with steps that double and then by halves.
- The list must be sorted and hold each row once.
