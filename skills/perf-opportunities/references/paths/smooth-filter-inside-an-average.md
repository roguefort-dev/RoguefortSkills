# Smooth filter inside an average

Problem: Average many samples of a picture for each pixel, each read through a smooth filter of 4 x 4 texels.

Search words: bicubic, stochastic, monte carlo, texture fetch

## Versions

- **A**: all 16 texels, each times the product of its two weights
- **B** `skia-072`: each row of 4 mixed first, then the 4 rows
- **C** `libvips-049`: four reads between texels, their weights from one product
- **D** `libvips-049`: one of these four mixed reads, chosen at random by its weight. Not exact.
- **E** `cycles-009`: one texel, chosen at random with its weight as probability. Not exact.

## Go straight to

- size: any; use: the number of samples for a pixel is fixed: **E** (`cycles-009`). Gain over A 1.20-2.1x, B 1.03-1.53x, C 1.44-2.1x, D 1.10-2.6x.
  - If the result must be exact: **B** (`skia-072`). Gain over A 1.08-1.46x, C 1.08-1.85x.
- shape: smooth picture, a pixel covers 8 or more texels; use: least noise in a given time (fewest scatter at the time): **E** (`cycles-009`). Gain over A 1.07-1.40x, B 1.00-1.21x, C 1.23-1.40x, D 1.08-1.64x.
  - If the result must be exact: **B** (`skia-072`). Gain over A 1.05-1.19x, C 1.09-1.39x.
- shape: noisy picture, or a pixel covers about one texel; use: least noise in a given time (fewest scatter at the time): **B** (`skia-072`). Gain over A 1.00-1.21x, C 1.04-1.40x, D 1.46-5.9x, E 1.58-4.4x.

## Notes

- See the path `weights-of-four-corners` if a pixel is taken from the 2 x 2 around it.
- D and E need weights that are all above 0; C, D and E need weights that add up to 1.
- C and D divide by the sum of a pair of weights: it must not be 0.
- D and E are wrong for ever, not only noisy, if a sample goes through a curve (a square, a tone curve, a test against a limit) before the average.
- Not exactly the same result: within the noise of the average: A, B and C differ by rounding only, D and E read one part of the filter at random, so single samples differ and the mean over many is right.
