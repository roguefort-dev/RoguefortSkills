# Scales that are often all equal

Problem: Add up value times scale over the positions of a list; for many blocks all scales are the same number.

Search words: weighted sum, dot product, uniform, dequantize

## Versions

- **A**: value and scale are loaded one by one for each position
- **B** `astcenc-021`: a flag of the block says that all scales are equal; then only the values are loaded, and the sum is multiplied once
- **C**: value and scale are loaded with two gather instructions. Needs AVX2.
- **D** `astcenc-021`: two gathers, or one if the flag of the block is set. Needs AVX2.
- **E** `zstd-067`: value times scale is worked out once for the whole block, and all lists load from this one array. Not if only one list reads a block.
- **F** `zstd-067`: the same, loaded with a gather instruction. Needs AVX2. Not if only one list reads a block.

## Go straight to

- shape: the scales of no block are all equal: **E** (`zstd-067`). Gain over A 1.13-1.40x, B 1.13-1.39x, C 1.64-2.3x, D 1.64-2.3x, F 1.24-1.34x.
  - If only one list reads a block: **A**. Gain over B 0.94-1.00x, C 1.45-1.69x, D 1.46-1.68x.
- shape: the scales of about half of the blocks are all equal:
  - Compiled for plain x86-64: **B** (`astcenc-021`). Gain over A 1.10-1.18x, C 1.62-1.98x, D 1.37-1.53x, E 0.84-1.00x, F 1.12-1.30x. Slower than E in "lists of 144, half of the blocks constant: ns per item" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **E** (`zstd-067`). Gain over A 1.21-1.40x, B 1.05-1.20x, C 1.86-2.4x, D 1.52-1.83x, F 1.24-1.35x.
    - If only one list reads a block: **B** (`astcenc-021`). Gain over A 1.11-1.17x, C 1.77-1.97x, D 1.45-1.53x.
- shape: the scales of all blocks are all equal: **B** (`astcenc-021`). Gain over A 1.32-1.50x, C 2.0-2.5x, D 1.30-1.38x, E 1.03-1.29x, F 1.36-1.69x.
- Anything else: **B** (`astcenc-021`), the best over all measured cases without special needs. Gain over A 1.00-1.50x.

## Notes

- See the path `values-joined-to-an-index-list` if the values and weights are the same for many tables.
- Measured with blocks of 144 values and four lists for each block. With fewer lists, or short lists, the array of products costs more than it saves.
- The gather instructions were slower than single loads here (Zen 4); other processors can differ.
- The flag was there already. Finding out whether all scales are equal was not timed.
- A gather instruction does not test the positions: one that lies outside of the block reads foreign memory.
- Not exactly the same result: within rounding, as the sums are made in other lanes and the equal scale is multiplied once.
