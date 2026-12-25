# Place of a coefficient in the scan

Problem: A stream names the last used coefficient of a block by column and line; find its number in the scan order.

Search words: hevc, video decoder, inverse permutation, diagonal scan

## Versions

- **A**: the table of the scan is gone through from its end until column and line agree
- **B**: the same walk over groups of 4 x 4 first, then inside one group
- **C** `ffmpeg-125`: square blocks: the number follows from column and line by a formula; other blocks: the walk of B
- **D** `ffmpeg-125`: a formula for blocks with any two sides
- **E** `pcsx2-147`: a table for each block size, made once, holds the number for each column and line

## Go straight to

- size: any: **E** (`pcsx2-147`). Gain over A 8.6-1204x, B 2.3-33x, C 1.55-9.6x, D 1.83-4.2x.

## Notes

- See the path `places-from-a-sorted-order` if the table of E is to be made from the scan.
- The tables of E for all 25 sizes from 4 x 4 to 64 x 64 have 15,376 places, of one or two bytes each. They were in the cache when this was timed.
- B to D fit only a scan along diagonals in groups of 4 x 4. A and E take any order.
- Test column and line against the sides of the block first. For a place outside, A walks past the front of its table, and E reads a wrong place.
