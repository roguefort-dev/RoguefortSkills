# Guesses at whole offsets

Problem: Take a block from a reference picture at an offset that is often a whole number of pixels, and measure its error.

Search words: motion compensation, sad, interpolation, subpixel

## Versions

- **A**: the filter for fractions runs for every offset, with 16 lanes
- **B** `x264-044`: at a whole offset the block is copied without a filter
- **C** `sqlite-071` + `jpegturbo-064`: at a whole offset the reader gets a pointer into the reference picture

## Go straight to

- hits: 60% or more of the offsets are whole: **B** (`x264-044`). Gain over A 1.39-1.98x, C 0.90-0.96x. Slower than C in "100 percent of the guesses at whole offsets: ns per guess" (compiled for plain x86-64).
- hits: 10% of the offsets are whole: **A**. Gain over B 0.95-0.96x, C 0.95x.
- Anything else: **B** (`x264-044`), the best over all measured cases without special needs. Gain over A 1.04-1.98x.

## Notes

- See the path `errors-against-one-block` if many ready candidates are compared with one block.
- See the path `filter-with-few-taps` if the offsets are fractions and the filter has to run.
- In C the reader must take the line length together with the pointer, and nobody may write into the block.
