# Product with one bit vectors

Problem: Multiply a query of 4-bit numbers with many stored vectors that have one bit for each number.

Search words: bit plane, hamming, binary quantization, vector search

## Versions

- **A**: each stored bit has a byte of its own; products are added in 32 bits. Takes more memory.
- **B** `highway-073`: the same with sums in lanes of 16 bits. Takes more memory.
- **C** `faiss-104`: the query is cut into 4 bit planes; for each plane AND with the stored bits, and the set bits are counted
- **D** `faiss-104` + `faiss-103`: the same, but the bits are counted in the bytes of a vector

## Go straight to

- size: vectors of 64 bits: **B** (`highway-073`). Gain over A 1.16-1.88x, C 0.99-1.68x, D 1.59-2.1x.
  - If memory is tight: **C** (`faiss-104`). Gain over D 1.24-1.60x.
- size: vectors of 256 bits or more: **C** (`faiss-104`). Gain over A 1.18-3.6x, B 1.05-3.5x, D 0.88-3.2x. Slower than D in "100000 stored vectors of 1024 bits, query of 4 bits, ns per vector" (compiled for plain x86-64).
- Anything else: **C** (`faiss-104`), the best over all measured cases without special needs. Gain over A 1.12-3.6x.

## Notes

- See the path `product-of-half-byte-codes` if the stored numbers have 4 bits.
- See the path `ones-in-a-bitmap` if only the set bits are counted.
- A byte for each bit takes 8 times the memory.
- The bits stand in whole words of 64; fill the last one up with zeros.
