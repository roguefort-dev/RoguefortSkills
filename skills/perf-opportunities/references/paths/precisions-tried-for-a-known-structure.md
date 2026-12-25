# Precisions tried for a known structure

Problem: Try every precision for one structure and keep the one with the smallest error, or with the smallest sum of error and bits.

Search words: exhaustive search, quantization

## Versions

- **A**: all 12 precisions
- **B** `astcenc-001`: the first structure tries all precisions; its best one is the finest that the later structures try. Not exact.
- **C** `x264-011`: a formula with the length of the line estimates the best precision; only that one and its two neighbours are tried. Not if the error may not grow by a tenth or more, also for blocks with an edge or several objects. Not if the error may be at most 1% larger than that of the full search. Not exact.
- **D** `zstd-003`: from coarse to fine; the search stops when the cost is more than half above the best one. Not if the error may be at most 1% larger than that of the full search. Not exact.

## Go straight to

- use: only the error counts: **C** (`x264-011`). Gain over A 2.5-2.8x, B 2.3-2.7x, D 1.43-2.6x.
  - If the error may not grow by a tenth or more, also for blocks with an edge or several objects: **D** (`zstd-003`). Gain over A 0.96-1.79x, B 0.96-1.76x.
    - If the error may be at most 1% larger than that of the full search: **A**. Gain over B 0.92-1.02x.
- use: each bit has a price: **C** (`x264-011`). Gain over A 3.4-4.4x, B 0.79-3.5x, D 1.73-4.2x. Slower than B in "edge of two colours, lines known, each bit has a price: ns per block" (compiled for plain x86-64).
  - If the error may not grow by a tenth or more, also for blocks with an edge or several objects: **B** (`astcenc-001`). Gain over A 1.12-5.0x, D 1.20-2.3x.
    - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `settings-tried-for-each-structure` if the structure is open too.
- Not exactly the same result: within the loss of quality: A finds the best, B is nearly always within 1% of it, D within 3%; C lost most of all where a block has an edge or several objects.
