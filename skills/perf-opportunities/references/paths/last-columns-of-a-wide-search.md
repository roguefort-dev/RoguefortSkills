# Last columns of a wide search

Problem: Add up differences to 8 neighbouring positions, for a block whose width is not a multiple of the vector.

Search words: masked load, sad, block matching, broadcast

## Versions

- **A**: the columns that are left over are added sample by sample
- **B**: the samples that are left over are collected in an array and loaded as a vector
- **C** `svtav1-098`: for each column that is left over, the sample is spread to all lanes and compared with 8 positions at once
- **D** `h2o-077`: a whole vector is loaded and the lanes behind the edge are masked away. Not if the bytes behind the row may not be read.

## Go straight to

- size: any: **C** (`svtav1-098`). Gain over A 2.2-10x, B 4.3-24x, D 0.91-5.0x.

## Notes

- See the path `block-in-a-search-window` if the question is which positions to test and when to stop, for a block of 16 x 16.
- C adds in 16 bits: left columns times rows must stay small enough that no sum passes 65,535. In taller blocks the sums must be widened in between.
