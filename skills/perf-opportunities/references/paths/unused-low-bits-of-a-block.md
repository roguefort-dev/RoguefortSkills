# Unused low bits of a block

Problem: How many low bits are zero in every sample of a block.

Search words: wasted bits, trailing zeros, flac, ctz

## Versions

- **A**: a full pass over the block for each bit
- **B** `croaring-022`: a pass for each bit that ends at the first sample with that bit
- **C** `flac-024`: the samples are joined with or; the loop ends at the first odd result
- **D**: the samples are joined with or, to the end of the block
- **E** `flac-024`: as C, but tested only after each 64 samples
- **F** `velox-026`: or and and over the whole block
- **G**: the smallest count of trailing zeros over all samples

## Go straight to

- size: any; hits: an odd sample comes at once: **C** (`flac-024`). Gain over A 124-328x, B 1.10-1.42x, D 58-60x, E 1.63-2.7x, F 63-109x, G 65-4218x.
- size: any; hits: no odd sample in the block: **D**. Gain over A 1.31-51x, B 7.5-92x, C 7.6-16x, E 2.2-2.7x, F 1.01-1.91x, G 1.07-73x.
- size: any; hits: some blocks have an odd sample, or it comes late: **E** (`flac-024`). Gain over A 8.6-29x, B 11-38x, C 4.0-7.4x, D 1.46-4.2x, F 1.47-8.0x, G 1.56-121x.
- Anything else: **E** (`flac-024`), the best over all measured cases without special needs. Gain over A 0.51-202x. Slower than A in "silence, blocks of 4096: ns for a block" (compiled with AVX-512).

## Notes

- If all samples are zero, the result has to be set by hand. F also tells which bits are one in every sample.
