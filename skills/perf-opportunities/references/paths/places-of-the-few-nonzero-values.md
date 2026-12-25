# Places of the few nonzero values

Problem: List the places of the values that are not zero in a block of 64 numbers of 16 bits.

Search words: coefficient, movemask, trailing zeros, jpeg, entropy

## Versions

- **A**: each value is tested, with a branch
- **B**: the place is always written, and the end moves on by the test
- **C** `highway-073`: the values that are not zero are counted with vectors first, and the loop of A stops after the last one
- **D** `highway-073`: the same count, and the loop of B stops after the last one
- **E** `jpegturbo-079`: vectors make a word with a bit for each value; a loop goes from one set bit to the next
- **F** `x264-092`: the same word of bits; the length of each run of zeros is taken from it and shifted out
- **G** `croaring-034`: the same word of bits; for each byte of it a table of 256 entries gives up to 8 places at once
- **H** `jpegturbo-079` + `jpegturbo-052` + `croaring-034`: the set bits are counted; few go through the loop of E, many through the table of G

## Go straight to

- hits: at most about 1 value in 8 is not zero: **E** (`jpegturbo-079`). Gain over A 9.3-11x, B 2.8-6.6x, C 2.7-9.9x, D 1.82-5.2x, F 0.81-1.32x, G 1.21-2.3x, H 1.01-1.05x. Slower than F in "nearly all zero, 256 KB: ns per block" (compiled for plain x86-64).
- hits: half of the values or more are not zero, or full and empty blocks follow each other without order: **G** (`croaring-034`). Gain over A 3.3-23x, B 2.3-2.9x, C 3.8-23x, D 3.1-4.0x, E 2.0-3.4x, F 2.9-5.5x, H 1.07-1.63x.
- Anything else: **H** (`jpegturbo-079` + `jpegturbo-052` + `croaring-034`), the best over all measured cases without special needs. Gain over A 3.1-20x.

## Notes

- See the path `map-of-a-sparse-block` if a map of the values is wanted and not a list of their places.
- See the path `mostly-zero-bytes-times-a-small-matrix` if the values are multiplied with a small matrix afterwards.
- G and H write up to 8 entries too many, so the list needs room behind its end.
- The table of G takes 4 KB.
