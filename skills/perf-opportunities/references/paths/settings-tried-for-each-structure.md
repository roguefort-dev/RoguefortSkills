# Settings tried for each structure

Problem: For each block, try every structure with every precision and keep the pair with the smallest error.

Search words: bc7, texture compression, rate-distortion, pruning

## Versions

- **A**: all precisions for all structures
- **B** `astcenc-001`: the best precision of the simplest structure is the finest one that the other structures try. Not exact.
- **C** `x264-011`: a formula with the length of the line estimates the best precision; only that one and its two neighbours are tried. Not if the error may be at most 1% larger than that of the full search. Not exact.
- **D** `zstd-003`: more parts are tried until the best error of a number of parts is above that of the number before. Not exact.
- **E** `libdeflate-014`: more parts are tried only while the last step gained at least 10%. Not if the error may be at most 1% larger than that of the full search. Not exact.
- **F** `astcenc-003`: a family of divisions, best ideal line first, is left as soon as one of them is more than a tenth worse than the best. Not exact.
- **G** `zstd-003`: the search ends when the error is below a fixed target. Not if no fixed error is good enough for every block. Not exact.
- **H** `astcenc-092`: a block that the simplest structure already fits well tries at most two parts. Not exact.
- **I** `folly-159`: two precisions of the simplest structure first; the full search only if their error is above a fixed target. Not if no fixed error is good enough for every block. Not if the error may be at most 1% larger than that of the full search. Not exact.
- **J** `x264-007`: two precisions are probed, then the search goes on only to the better side. Not if the error may be at most 1% larger than that of the full search. Not exact.
- **K** `embree-010`: a structure is tried only if its ideal lines beat the best result
- **L** `astcenc-001` + `astcenc-003` + `zstd-003`: B, D and F together. Not exact.

## Go straight to

- shape: blocks of one kind: nearly flat, a ramp, an edge, or several objects: **G** (`zstd-003`). Gain over A 1.76-40x, B 1.73-39x, C 1.36-30x, D 1.32-21x, E 1.32-19x, F 1.49-31x, H 1.71-16x, I 0.83-1.88x, J 1.67-37x, K 1.75-40x, L 1.13-16x. Slower than I in "smooth ramp: ns per block" (compiled for plain x86-64).
  - If no fixed error is good enough for every block: **L** (`astcenc-001` + `astcenc-003` + `zstd-003`). Gain over A 1.53-3.3x, B 1.50-3.3x, C 1.20-2.6x, D 1.14-1.41x, E 1.11-1.40x, F 1.33-2.6x, H 0.87-1.55x, J 1.45-3.1x, K 1.52-3.3x. Slower than H in "edge of two colours: ns per block" (compiled with AVX-512).
    - If the result must be exact: **A**. Gain over K 0.99-1.01x.
- shape: noise: **C** (`x264-011`). Gain over A 1.24-1.34x, B 1.25-1.34x, D 1.24-1.34x, E 1.20-1.30x, F 1.21-1.28x, G 1.25-1.35x, H 1.24-1.34x, I 1.28-1.38x, J 1.09-1.13x, K 1.24-1.34x, L 1.20-1.28x.
  - If the error may be at most 1% larger than that of the full search: **A**. Gain over B 1.00x, D 1.00x, F 0.95-0.97x, G 1.00-1.01x, H 1.00x, K 1.00x, L 0.95-0.97x.
- shape: all kinds mixed: **G** (`zstd-003`). Gain over A 3.9x, B 3.8x, C 2.9-3.1x, D 2.3x, E 2.2x, F 3.1-3.3x, H 2.1-2.2x, I 1.34x, J 3.6x, K 3.8-3.9x, L 1.85-1.88x.
  - If no fixed error is good enough for every block: **L** (`astcenc-001` + `astcenc-003` + `zstd-003`). Gain over A 2.1x, B 2.0-2.1x, C 1.58-1.65x, D 1.20-1.26x, E 1.15-1.20x, F 1.68-1.74x, H 1.14-1.18x, J 1.92-1.94x, K 2.0-2.1x.
    - If the result must be exact: **A**. Gain over K 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `precisions-tried-for-a-known-structure` if only the precision is still open.
- See the path `pattern-with-the-best-fit` if there is one trial for each way to split the block.
- The error of G and I is allowed to rise up to the target, so on easy blocks it is far above the best one that can be had.
- K is exact only as long as rounding never makes the error smaller than that of the ideal line.
- Not exactly the same result: within the loss of quality: A and K found the best pair in all blocks, B and H nearly always; C more than doubled the error for blocks with several objects.
