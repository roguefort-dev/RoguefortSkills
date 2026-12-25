# Bits of listed rows

Problem: Build a bitmap from another one: bit i of the result is the bit of row index[i] of the source.

Search words: selection vector, permute

## Versions

- **A**: a branch for each row that sets or clears the bit in the result in memory
- **B** `duckdb-095`: each bit put into the word in memory with shifts and masks, no branch
- **C** `ffmpeg-260`: 64 bits are gathered in a register, then the word is stored
- **D** `meshopt-050`: 64 bits are written as bytes first; one multiplication packs eight of them
- **E** `ffmpeg-260`: the word in a register, filled from eight gathered source words at a time. Needs AVX2.
- **F** `ffmpeg-260` + `duckdb-101`: first and last index of each 64 rows are compared: if nothing lies between, the word is made from two source words by a shift, else in a register. Not if the list may fall or hold a row twice.

## Go straight to

- order: rows at random, or rising with gaps: **E** (`ffmpeg-260`). Gain over A 1.69-11x, B 2.6-3.7x, C 1.40-1.62x, D 1.12-1.65x, F 1.40-1.59x.
  - On a processor without AVX2: **C** (`ffmpeg-260`). Gain over A 1.07-7.5x, B 1.63-2.1x, D 0.91-1.14x, F 0.96-1.02x.
- order: rising, in unbroken runs of a few hundred rows: **F** (`ffmpeg-260` + `duckdb-101`). Gain over A 5.4-22x, B 6.0-7.2x, C 2.8-3.0x, D 2.9-3.4x, E 1.93-2.1x.
  - If the list may fall or hold a row twice: **E** (`ffmpeg-260`). Gain over A 2.7-11x, B 2.9-3.7x, C 1.41-1.45x, D 1.49-1.61x.
    - On a processor without AVX2: **C** (`ffmpeg-260`). Gain over A 1.91-7.4x, B 2.0-2.1x, D 1.13x.
- Anything else: **C** (`ffmpeg-260`), the best over all measured cases without special needs. Gain over A 1.05-7.5x.

## Notes

- See the path `three-valued-and-of-conditions` if several bitmaps are joined row by row, without a list of rows.
- See the path `three-valued-and-of-flag-bytes` if flags in bytes are joined, without a list of rows.
- The test of F is right only for a list that rises and holds no row twice; else first and last index may fit although the rows between do not.
- Test each index against the length of the source, also in the gathered version.
- Not exactly the same result: within the bits behind the last row in the last word: A and B leave them as they were, the others clear them.
