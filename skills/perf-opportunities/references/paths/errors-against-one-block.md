# Errors against one block

Problem: Compare one block of 16 x 16 pixels with many candidates by the variance of the differences.

Search words: motion estimation

## Versions

- **A**: two sums in a loop over single pixels
- **B**: 16 lanes: differences, their sum and one running sum of squares. Needs AVX2.
- **C** `redis-116`: the same with four running sums of squares. Needs AVX2.
- **D**: the difference without its sign in bytes, squares after widening. Needs AVX2.
- **E** `x264-065`: four candidates in one loop, so that a source row is loaded once for all. Needs AVX2.
- **F** `faiss-017`: the sums of the source are made once; for a candidate its own sums and the products with the source. Needs AVX2.
- **G** `faiss-017` + `svtav1-093`: the same with byte products; the top bit of one factor is flipped, and the sum is put right. Needs AVX-512.
- **H** `highway-057`: the difference in bytes as both factors; its top bit is split off for the signed side. Needs AVX-512.

## Go straight to

- size: 1 candidate for a block: **B**. Gain over A 2.3-2.5x, C 0.97-1.10x, D 1.12-1.14x, E 0.99-1.05x, F 1.21-1.28x, G 1.14-1.31x, H 1.03-1.16x.
  - On a processor without AVX2: **A**.
- size: 4 candidates for a block: **E** (`x264-065`). Gain over A 2.7-3.2x, B 1.00-1.11x, C 1.00-1.15x, D 1.11-1.23x, F 1.10-1.22x, G 0.95-1.08x, H 1.07-1.23x.
  - On a processor without AVX2: **A**.
- size: 64 candidates for a block: **E** (`x264-065`). Gain over A 3.4-5.8x, B 1.05-1.35x, C 1.05-1.42x, D 1.14-1.52x, F 1.15-1.47x, G 0.90-1.01x, H 1.14-1.37x. Slower than G in "64 candidates, near by: ns per candidate" (compiled for plain x86-64).
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `guesses-at-whole-offsets` if the candidate still has to be made from a reference picture.
- G and H also need the instructions for byte products (AVX-512 VNNI).
