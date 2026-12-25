# Restoring from a prediction

Problem: Make samples from stored differences: each sample is the difference plus a prediction from the 1 to 32 samples before it, so none can be made before the last one is known.

Search words: lpc, flac, linear prediction, decoder

## Versions

- **A**: an inner loop over the coefficients
- **B** `cmsisdsp-006`: a loop of its own for each length from 1 to 12, unrolled by the compiler
- **C** `cmsisdsp-006`: the length is rounded up to 4, 8, 12, 16 or 32 with zeros as coefficients. Not if there are no 32 readable places in front of the block.

## Go straight to

- size: 1 to 12 coefficients: **A**. Gain over B 1.34-1.87x, C 1.89-4.7x.
- size: 32 coefficients: **C** (`cmsisdsp-006`). Gain over A 1.50-1.76x, B 1.50-1.76x.
  - If there are no 32 readable places in front of the block: **A**. Gain over B 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `prediction-of-a-length-known-late` if the differences are to be made from the samples.
- See the path `long-filter-on-whole-numbers` if all samples are known, and the differences are worked out.
- A table of functions (`dolphin-089`) in place of the switch calls the same loops and took the same time.
- With few coefficients the simple loop wins. Probably the unrolled loops lose there because they read several samples with one wide load, and the newest of them was only just stored as a single number, so the load must wait. A loop that keeps the last samples in registers was not measured.
