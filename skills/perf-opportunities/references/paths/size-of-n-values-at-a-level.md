# Size of n values at a level

Problem: The packed size in bits of n values at a level, where a level packs plain bits, or three or five values together with some bits more.

Search words: trit, quint, bise, astc

## Versions

- **A**: a branch on the kind of level, then a division that rounds up
- **B** `astcenc-031`: a table gives factor and divisor for each level; one formula with a division by a variable
- **C** `astcenc-031` + `jpegturbo-041`: the same formula, but the division is a multiply and a shift with a constant from the table
- **D** `ffmpeg-069`: a table of all sizes, all levels of one n side by side
- **E** `ffmpeg-069`: a table of all sizes, all n of one level side by side

## Go straight to

- size: up to about 200 values: **D** (`ffmpeg-069`). Gain over A 2.4-10x, B 1.94-2.0x, C 1.43-1.93x, E 1.11-1.24x.
- size: up to about 100,000 values: **C** (`astcenc-031` + `jpegturbo-041`). Gain over A 4.1-5.1x, B 1.39-1.57x, D 1.40-1.72x.
- Anything else: **D** (`ffmpeg-069`), the best over all measured cases without special needs. Gain over A 2.4-10x.

## Notes

- See the path `largest-level-that-fits` if the largest level that fits a limit is wanted.
- The constant of C is right only up to a largest count: test it against the division for each count and level that can occur.
- D and E read past the end for a count above the largest one of the table: test it first if it comes from outside.
