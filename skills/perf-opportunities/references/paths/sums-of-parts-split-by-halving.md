# Sums of parts split by halving

Problem: Split a block into 1, 2, 4 and more equal parts and give the sum of every part at each level.

Search words: pyramid, flac, rice, residual

## Versions

- **A**: each level reads the whole block again
- **B** `libvips-002`: only the finest parts are added up from the block; each coarser level adds pairs of sums
- **C** `brotli-017`: the block is read once and the running total is kept at each border; a sum is the difference of two totals
- **D** `libvips-002`: one pass; as soon as both halves of a part are complete, their sums are added

## Go straight to

- size: any: **B** (`libvips-002`). Gain over A 2.7-8.2x, C 1.01-1.33x, D 1.00-2.4x.

## Notes

- See the path `statistics-of-a-block-and-its-parts` if sums of the whole block without one part are wanted too.
- See the path `all-smaller-levels-of-an-image` if a picture is halved again and again.
- C needs a total wide enough for the whole block. With floats, differences of large totals lose digits.
- D is the form for data that streams past only once.
- Not exactly the same result: within rounding for floats; whole numbers give the same sums.
