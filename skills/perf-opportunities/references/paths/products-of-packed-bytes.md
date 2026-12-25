# Products of packed bytes

Problem: A kernel multiplies a matrix with vectors, both stored as signed bytes with a scale for each block of 32 numbers.

Search words: int8, quantized, dot4i8packed, integer dot product

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each byte is loaded alone, turned into a float and scaled
- **B**: the 32-bit word is loaded again for each byte, which is shifted out of it, turned into a float and scaled
- **C** `ispc-047`: each word is loaded once and gives four bytes, which are turned into floats and scaled
- **D** `ispc-047`: the same, but the scale is multiplied into the sum of a block; a stored sum of the vector block takes care of the offset
- **E** `lucene-090`: each byte is loaded alone; the products are whole numbers, and scale and stored sum come once for each block
- **F** `ispc-047` + `lucene-090`: each word gives four bytes, the rest as E
- **G** `lucene-090` + `redis-133`: the instruction dot4I8Packed multiplies and adds four pairs of bytes in two words, the rest as E
- **H** `lucene-090` + `redis-133`: the same, and four words are loaded at once
- **I** `lucene-090` + `redis-133`: as H, but the sum begins with the bits of a large float, so that a subtraction replaces the conversion to a float

## Go straight to

- size: any: **H** (`lucene-090` + `redis-133`). Gain over A 5.8-20x, B 2.2-4.6x, C 2.2-4.9x, D 2.9-5.6x, E 5.7-20x, F 1.78-2.0x, G 0.99-1.29x, I 0.99-1.02x.

## Notes

- See the path `packed-matrix-by-few-vectors` if the vectors are floats and the matrix has 4-bit codes.
- See the path `product-of-rounded-vectors` if the processor does the work.
- The offset of the matrix needs the sum of each block of the vectors, stored beside their scale. This was not timed.
- Not exactly the same result: within rounding: from D on the scales are multiplied once for each block and not with each number.
