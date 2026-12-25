# Short filter in 16 bit floats

Problem: Run a 3 x 3 filter over a picture with many channels in tiles that need fewer products, with numbers stored as 16-bit floats, and lose as few digits as possible.

Search words: winograd, half precision, fp16, convolution, rounding error

## Versions

- **A**: tiles of 4 x 4 results from the points 0, 1, -1, 2, -2; all steps in 16 bits
- **B** `ncnnvk-013`: tiles of 4 x 4 from the points 0, r, -r, r/2, -r/2 with r the root of 2; all steps in 16 bits
- **C** `filament-091` + `vkfft-021`: as A, with 16-bit floats in memory but transforms and sums in 32 bits. Not if sums in 32 bits cost too much.
- **D** `ncnnvk-013` + `filament-091` + `vkfft-021`: as B, with transforms and sums in 32 bits. Not if sums in 32 bits cost too much.
- **E**: tiles of 2 x 2 from the points 0, 1, -1; all steps in 16 bits. Not if there is no time for more products than a tile of 4 x 4 needs.
- **F** `filament-091` + `vkfft-021`: tiles of 2 x 2, with transforms and sums in 32 bits. Not if there is no time for more products than a tile of 4 x 4 needs. Not if sums in 32 bits cost too much.
- **G**: no tiles: nine products for each result and channel; all steps in 16 bits. Not if there is no time for more products than a tile of 4 x 4 needs.
- **H**: tiles of 6 x 6 with the points 2 and 1/2 and their negatives added; all steps in 16 bits
- **I**: tiles of 6 x 6 with the points of B and 1, -1; all steps in 16 bits
- **J** `filament-091` + `vkfft-021`: as H, with transforms and sums in 32 bits. Not if sums in 32 bits cost too much.
- **K** `filament-091` + `vkfft-021`: as I, with transforms and sums in 32 bits. Not if sums in 32 bits cost too much.

## Go straight to

- use: mean error of a result (fewest thousandths): **F** (`filament-091` + `vkfft-021`). Gain over A 7.9-12x, B 4.1-5.7x, C 4.0-6.0x, D 1.98-2.8x, E 1.81-1.82x, G 2.0-2.7x, H 17-25x, I 51-77x, J 7.7-12x, K 24-37x.
  - If there is no time for more products than a tile of 4 x 4 needs: **D** (`ncnnvk-013` + `filament-091` + `vkfft-021`). Gain over A 4.0-4.1x, B 2.0-2.1x, C 2.0-2.1x, H 8.3-8.6x, I 26-27x, J 3.9-4.1x, K 12-13x.
    - If sums in 32 bits cost too much: **B** (`ncnnvk-013`). Gain over A 1.92-2.0x, H 4.0-4.3x, I 12-13x.
- use: largest error of a result (fewest thousandths): **F** (`filament-091` + `vkfft-021`). Gain over A 24-52x, B 5.5-11x, C 10-19x, D 2.5-5.8x, E 2.0-2.2x, G 4.1-4.8x, H 63-90x, I 71-129x, J 23-53x, K 30-61x.
  - If there is no time for more products than a tile of 4 x 4 needs: **D** (`ncnnvk-013` + `filament-091` + `vkfft-021`). Gain over A 9.0-9.4x, B 1.88-2.2x, C 3.3-4.0x, H 16-25x, I 22-28x, J 9.1x, K 10-12x.
    - If sums in 32 bits cost too much: **B** (`ncnnvk-013`). Gain over A 4.3-4.8x, H 8.3-12x, I 12-13x.

## Notes

- See the path `convolution-3x3-with-many-channels` if the time of the tiles on a graphics card is the question.
- See the path `matrix-product-in-16-bits` if a compute kernel multiplies whole matrices.
- Nothing was timed: the errors were counted against 64-bit floats, as a share of the usual size of a result.
- If more products are allowed but all steps must stay in 16 bits, take E.
- The larger the tile, the fewer products for each result and the larger the error. Tiles of 6 x 6 lost far more than those of 4 x 4 in 16 bits, and the points with the root of 2 did not help them.
- The weights must be transformed with the same points as the picture, in more than 16 bits, and rounded only at the end.
- Not exactly the same result: within rounding, which is what the cases compare.
