# Weighted mean by softmax

Problem: Work out the mean of many vectors on one thread, weighted by the exponential of a score for each, where a first pass finds the largest score and a second one adds up.

Search words: attention, log-sum-exp, online algorithm

## Versions

- **A**: both passes work out every score
- **B** `speexdsp-052`: the first pass writes the scores to an array that is kept between the calls; the second one reads them. Not if there is no room for one number for each vector.
- **C** `ggmlvk-004`: one pass that keeps the largest score so far; when a larger one comes, the sums are made smaller to fit
- **D** `ggmlvk-004` + `eigen-062`: the same for blocks of 64 scores: work them out, find their largest, correct the sums at most once, add up the block

## Go straight to

- size: any:
  - Compiled for plain x86-64: **B** (`speexdsp-052`). Gain over A 1.46-1.61x, C 1.61-3.0x, D 1.01-1.23x.
    - If there is no room for one number for each vector: **D** (`ggmlvk-004` + `eigen-062`). Gain over A 1.30-1.46x, C 1.59-2.4x.
  - Compiled with AVX-512 allowed: **D** (`ggmlvk-004` + `eigen-062`). Gain over A 1.38-1.50x, B 0.91-1.02x, C 1.06-2.3x.

## Notes

- See the path `weighted-mean-by-softmax-in-threads` if several threads share the vectors.
- See the path `softmax-of-scores` if the shares themselves are wanted and not a mean.
- See the path `attention-with-stored-scores` if it runs on a graphics card.
- A score was a product of two vectors of 64 floats. The dearer a score is, the more A loses.
- C takes the exponentials one by one, the others 8 at a time.
- Skip scores of minus infinity (masked vectors) in C and D: before the first real score there is no largest one to compare with.
- Not exactly the same result: within rounding.
