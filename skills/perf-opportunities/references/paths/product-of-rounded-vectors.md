# Product of rounded vectors

Problem: Multiply one vector with many stored vectors, to find those with the largest product.

Search words: inner product, dot product, vector search, brute force

## Versions

- **A**: the vectors are stored as 32-bit floats
- **B**: one byte for each number; each vector is turned back into floats before its product. Not exact.
- **C** `faiss-051`: bytes times floats; the step and the offset are multiplied into the query once. Not exact.
- **D** `lucene-090`: the query is rounded to bytes, too; the product is made of whole numbers, and one stored sum for each vector corrects it. Not exact.
- **E** `lucene-090` + `highway-073`: the same, but the products are added in lanes of 16 bits, which are widened after every four additions. Not if the codes use all 8 bits instead of 0 to 127. Not exact.

## Go straight to

- size: any: **E** (`lucene-090` + `highway-073`). Gain over A 1.31-3.6x, B 3.3-5.4x, C 1.62-2.3x, D 1.01-1.85x.
  - If the codes use all 8 bits instead of 0 to 127:
    - Compiled for plain x86-64: **A**. Gain over B 1.96-2.6x, C 1.30-1.53x, D 0.98-1.37x.
    - Compiled with AVX-512 allowed: **D** (`lucene-090`). Gain over A 1.30-3.1x, B 3.2-5.3x, C 1.59-1.66x.
      - If the result must be exact: **A**.

## Notes

- Bytes need a quarter of the memory of floats. The stored sums of D and E need one more float for each vector.
- Of the true ten best, B to E found all but one to three in a hundred. If that is not enough, take more candidates and compare these again with the floats.
- The smallest and the largest number must be known when the vectors are stored; numbers outside are cut off.
- With short vectors of 64 numbers, and vectors of 64 bytes in the processor, D is as fast as E.
- Making the codes and the stored sums was not timed.
- The loops here take 16 numbers at once, E up to 64, and leave no rest. Fill the vectors up with zeros in the codes, or handle the rest one by one.
- Not exactly the same result: within half a step of the codes for each number: B to E work on rounded numbers and find nearly all of the ten best, not always all.
