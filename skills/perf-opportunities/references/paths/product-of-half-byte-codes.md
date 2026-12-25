# Product of half byte codes

Problem: Multiply one vector with many stored vectors of 4-bit numbers, two in each byte, and add up the products.

Search words: bit plane, popcount, dot product

## Versions

- **A**: each stored vector is unpacked into a new array, then products are added in 32 bits
- **B**: it is unpacked into an array on the stack
- **C** `highway-073`: the same, but the products are added in lanes of 16 bits, which are widened before they can overflow
- **D** `faiss-068`: 32 numbers at a time are unpacked, multiplied and added
- **E** `lucene-091`: the stored bytes stay packed; the loop takes the upper and the lower half of each byte and multiplies them with two halves of the query
- **F** `lucene-091` + `highway-073`: the same with sums in lanes of 16 bits
- **G** `lucene-091` + `highway-073`: the same with the instruction that multiplies bytes and adds neighbouring products. Needs AVX2.
- **H** `faiss-104`: both vectors are stored as 4 bit planes; 16 times AND and a count of bits. Needs a storage order of its own.
- **I** `faiss-104` + `faiss-103`: the same planes, but the bits are counted in the bytes of a vector. Needs a storage order of its own.

## Go straight to

- size: vectors of 64 to 1,024 numbers: **G** (`lucene-091` + `highway-073`). Gain over A 3.3-12x, B 2.6-4.7x, C 1.33-8.9x, D 1.21-6.0x, E 1.73-2.7x, F 1.00-1.78x, H 2.3-6.6x, I 2.8-7.5x.
  - On a processor without AVX2: **F** (`lucene-091` + `highway-073`). Gain over A 3.3-7.2x, B 2.6-2.8x, C 1.33-2.3x, D 1.21-1.98x, E 1.74-2.7x, H 3.3-6.3x, I 2.8-5.8x.

## Notes

- See the path `product-with-one-bit-vectors` if the stored numbers have one bit.
- The packed forms need the numbers stored so that the upper halves of the bytes belong to the first half of the vector.
- Compiled for plain x86-64 there is no such multiplication for bytes; there the version for AVX2 ran the code of the version with 16-bit lanes.
- Lanes of 16 bits hold 291 products of 4-bit numbers, or 145 pairs of them.
- The measured vector loops need whole vectors: a multiple of 64 numbers for the version for AVX2, of 32 for the others. Fill up with zeros or treat the rest alone.
