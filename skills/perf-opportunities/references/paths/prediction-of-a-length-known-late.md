# Prediction of a length known late

Problem: Subtract from each sample a prediction made of the 1 to 32 samples before it; the number of coefficients is known only when the block is read.

Search words: lpc, flac, residual, linear prediction

## Versions

- **A**: one loop over the samples and an inner loop over the coefficients
- **B** `cmsisdsp-006`: a switch over the length in front, with a loop of its own for each length from 1 to 12
- **C** `cmsisdsp-006`: the length is rounded up to 4, 8, 12, 16 or 32 with zeros as coefficients, and there is a loop for each of these
- **D** `cmsisdsp-008`: four coefficients at a time in the outer loop, all samples in the inner one

## Go straight to

- size: 1 to 12 coefficients: **B** (`cmsisdsp-006`). Gain over A 1.77-15x, C 1.16-1.86x, D 1.03-1.84x.
- size: 32 coefficients: **C** (`cmsisdsp-006`). Gain over A 1.32-3.2x, B 1.32-3.2x, D 0.93-1.10x.
- Anything else: **B** (`cmsisdsp-006`), the best over all measured cases without special needs. Gain over A 1.00-15x.

## Notes

- See the path `restoring-from-a-prediction` if the samples are to be made from the differences.
- See the path `long-filter-on-whole-numbers` if the products are summed in 64 bits.
- A table of functions (`dolphin-089`) in place of the switch calls the same loops and took the same time.
- The rounded length covers at most 32 coefficients. The first samples of a block have too few samples in front of them, so they go through the simple loop.
