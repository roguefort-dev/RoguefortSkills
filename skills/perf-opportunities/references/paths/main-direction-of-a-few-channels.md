# Main direction of a few channels

Problem: Find the main direction of colours by a few steps of a power iteration on the covariance matrix, where the values have a weight.

Search words: eigenvector, pca, square root

## Versions

- **A**: each value times the weight, the matrix divided by the number of colours, then the iteration
- **B** `ffmpeg-273`: the weight goes into the factor that is applied to the matrix once at the end
- **C** `embree-040`: neither weight nor number is applied, since the iteration brings the direction to length 1 anyway

## Go straight to

- size: any: **A**. Gain over B 0.92-0.99x, C 0.90-1.01x.

## Notes

- See the path `covariance-of-a-few-channels` for the sums of the matrix.
- C is right only if all channels have the same positive weight and only the direction is used, not its strength.
- Without the scale, very large or very small values can leave the range of a float in the iteration.
- All versions start with the first row of the matrix: if the first channel is the same in all colours, that row is zero and the result is not a number. Start with a row that is not zero.
- Not exactly the same result: within rounding.
