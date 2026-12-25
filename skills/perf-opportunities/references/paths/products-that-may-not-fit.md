# Products that may not fit

Problem: Multiply lists of unsigned 64-bit numbers in pairs; a product that does not fit becomes the largest number.

Search words: saturating, multiply-high, widening, clamp

## Versions

- **A**: a division tells whether the product fits: a > MAX / b
- **B** `ispc-025`: if both upper halves of 32 bits are not zero the product is too large; else the cross product and one addition decide; with branches
- **C** `ispc-025`: the same tests, joined without branches
- **D** `duckstation-225`: the overflow flag of the multiplication, and a branch
- **E** `fmt-039`: the product in 128 bits, and a branch if the upper half is not zero
- **F** `duckstation-225`: the overflow flag of the multiplication, and a conditional move
- **G** `polars-056` + `duckstation-225`: blocks of 64 pairs: if no factor has more than 32 bits the block is multiplied plainly, else as D
- **H** `ispc-025`: the tests of the halves for four pairs at once. Needs AVX2.

## Go straight to

- hits: all factors are below 2^32: **G** (`polars-056` + `duckstation-225`). Gain over A 5.9-7.9x, B 4.6-6.8x, C 6.1-8.0x, D 2.3-3.0x, E 2.3-3.0x, F 2.3-3.0x, H 1.17-1.47x.
- hits: one factor is large, all products fit: **H** (`ispc-025`). Gain over A 5.4-5.8x, B 10-11x, C 5.3-5.5x, D 1.95-2.1x, E 1.95-2.1x, F 1.94-2.1x, G 2.6-2.7x.
  - On a processor without AVX2: **F** (`duckstation-225`). Gain over A 2.8x, B 5.3x, C 2.7x, D 1.00x, E 1.00x, G 1.32x.
- hits: all products are too large: **H** (`ispc-025`). Gain over A 5.1-5.4x, B 1.62-1.73x, C 5.3-5.4x, D 2.9-3.1x, E 2.9-3.1x, F 1.95-2.1x, G 2.2-2.7x.
  - On a processor without AVX2: **B** (`ispc-025`). Gain over A 3.1x, C 3.2x, D 1.81x, E 1.81x, F 1.20x, G 1.36x.
- hits: half of the products are too large, in no order: **H** (`ispc-025`). Gain over A 15-16x, B 20-21x, C 5.2-5.4x, D 13x, E 11-12x, F 1.95-2.0x, G 2.7-12x.
  - On a processor without AVX2: **F** (`duckstation-225`). Gain over A 7.9x, B 10x, C 2.7x, D 6.5x, E 5.8x, G 6.3x.
- Anything else: **F** (`duckstation-225`), the best over all measured cases without special needs. Gain over A 2.6-8.0x.

## Notes

- See the path `size-times-count-below-a-limit` if one factor and the limit stay the same for many questions.
- Signed numbers need other limits for each sign.
- G falls back to D for each block with one large factor. If half of the products are too large, D costs a wrong guess for many pairs, so take F in its place there.
- A to F take one pair after the other; the compiler was kept from turning them into vectors. A build that may do so can bring some of them closer to H.
- Some compilers turn the test of A into the overflow flag of the multiplication when the limit is a constant, and A is then as fast as D. Here the limit was hidden, so A really divides.
