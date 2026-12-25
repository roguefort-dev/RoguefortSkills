# Statistics of a block and its parts

Problem: For a block of samples: sums of products for the whole, for each part, and for the whole without each part.

Search words: correlation, autocorrelation, leave-one-out, covariance

## Versions

- **A**: whole, parts and rests each read their samples again
- **B** `astcenc-040`: whole and parts are read; the sum of a rest is the whole minus the part. Not if the samples are floats and one part can be far louder than the rest.
- **C** `libvips-002` + `astcenc-040`: only the parts are read; the whole is their sum, a rest is the whole minus the part. Not if the samples are floats and one part can be far louder than the rest.
- **D**: only the parts are read; the whole and every rest are added up from the parts, in one pass from the left and one from the right
- **E** `brotli-017`: running totals are kept at the borders of the parts; every sum is a difference of two totals. Not if the samples are floats and one part can be far louder than the rest.

## Go straight to

- size: any: **D**. Gain over A 2.9-9.0x, B 1.92-2.0x, C 1.00-1.01x, E 1.00-1.11x.

## Notes

- See the path `sums-of-parts-split-by-halving` if a block is halved again and again and only the sums of the parts are wanted.
- See the path `sums-with-weights-and-their-complements` if each item has a weight w and the sums with 1-w are wanted too.
- C, D and E are equally fast. D is the one that never subtracts: a quiet rest beside a loud part keeps its digits.
- In B, C and E the last digits of a rest are lost with floats if a part is much larger than the rest. With whole numbers all versions are exact as long as no sum overflows.
- The parts must cover the block without a gap and without overlap.
- Each product joins a sample with an earlier one. A product across a border counts for the part of the newer sample, in all versions.
- Not exactly the same result: within rounding for floats, see the notes; whole numbers are the same.
