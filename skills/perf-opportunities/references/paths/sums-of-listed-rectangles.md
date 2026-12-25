# Sums of listed rectangles

Problem: Add up the pixels of each rectangle of a list; a new picture comes with each list.

Search words: summed area table, integral image, prefix sum, haar

## Versions

- **A**: the pixels of each rectangle are added
- **B** `brotli-017`: running sums along each row are stored first; a rectangle takes two entries for each of its rows. Takes more memory.
- **C** `x264-021`: a table with the sum of all pixels above and to the left is stored first; a rectangle takes four entries. Takes more memory.
- **D** `x264-021`: the same table, each row made in two steps: sums along the row, then the row above is added. Takes more memory.
- **E**: the sums of tiles of 16 x 16 pixels are stored first; a rectangle takes its whole tiles and adds the pixels around them

## Go straight to

- rate: all rectangles together have at most half as many pixels as the picture: **A**. Gain over B 3.6-78x, C 4.6-107x, D 4.1-105x, E 1.34-11x.
- rate: all rectangles together have one to three times the pixels of the picture; shape: sides of 100 pixels and more on average: **E**. Gain over A 1.08-1.74x, B 1.67-3.0x, C 1.85-4.1x, D 1.85-3.7x.
- rate: all rectangles together have more pixels than the picture; shape: many rectangles with sides below 40 pixels: **D** (`x264-021`). Gain over A 2.3-9.9x, B 1.55-3.2x, C 1.01-1.11x, E 2.4-11x.
  - If memory is tight: **A**. Gain over E 1.03-1.12x.
- rate: all rectangles together have 100 times the pixels of the picture or more; shape: sides of 100 pixels and more: **D** (`x264-021`). Gain over A 35-41x, B 3.4-3.7x, C 1.01-1.13x, E 17-19x.
  - If memory is tight: **E**. Gain over A 1.88-2.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sums-over-image-windows` if the sum around every pixel is wanted and all windows have one size.
- The time to make a table is part of each figure. If one picture serves several lists, count the rectangles of all of them.
- Large rectangles with between 3 and 100 times the pixels of the picture were not timed.
- The 32-bit entries of B, C and D may overflow. The difference is right as long as the sum of the rectangle itself fits into 32 bits.
