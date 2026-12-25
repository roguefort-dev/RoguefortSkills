# Largest level that fits

Problem: Given n values and a limit in bits, find the largest level whose packed size stays within the limit, or report that none does.

Search words: square root, log2, closed form

## Versions

- **A**: levels are tried from the top; for each a branch on the kind of level, then a division
- **B** `astcenc-031`: levels are tried from the top; factor and divisor from a table, then a division
- **C** `astcenc-031` + `jpegturbo-041`: the same, but the division is a multiply and a shift
- **D** `ffmpeg-069`: levels are tried from the top; the sizes come from a table, all levels of one n side by side
- **E** `ffmpeg-069`: the same, all n of one level side by side
- **F** `ffmpeg-069`: a table with the answer for each n and limit, made once

## Go straight to

- size: any: **F** (`ffmpeg-069`). Gain over A 21-24x, B 33-46x, C 21-25x, D 12-15x, E 12-14x.

## Notes

- See the path `size-of-n-values-at-a-level` if the size at a given level is wanted.
- The table of answers was measured for up to 216 values and limits below 128 bits; it grows with the product of both.
- A limit above the largest one of the table has to be cut to it or worked out, not masked.
