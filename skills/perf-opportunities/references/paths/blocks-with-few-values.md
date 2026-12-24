# Blocks with few values

Problem: Search the best parameters for many small blocks, some of which are simple (all equal, or a narrow range of values).

## Versions

- **A**: the full search for every block
- **B** `zstd-003`: the search stops when a candidate has no error
- **C** `astcenc-007`: blocks with all values equal get their answer directly
- **D** `brotli-025`: blocks with a narrow span take an exact path
- **E** `astcenc-029`: exact answer from a table of small ranges, tried until the first miss
- **F** `astcenc-029`: the same, all values looked up
- **G** `astcenc-029` + `zstd-003`: table first, then a search that stops at error 0

## Go straight to

- shape: a mixture of blocks, or two or three values far apart: **B** (`zstd-003`). Gain over A 1.91-5.0x, C 1.63-4.9x, D 1.25-4.9x, E 0.99-1.52x, F 0.97-1.46x, G 0.96-1.06x.
- shape: all values of a block equal: **C** (`astcenc-007`). Gain over A 44-120x, B 2.9-6.9x, D 3.7-4.5x, E 4.6-5.3x, F 3.8-4.5x, G 3.8-4.5x.
- shape: several values within a span that the exact path always covers:
  - Compiled for plain x86-64: **D** (`brotli-025`). Gain over A 44x, B 1.77x, C 44x, E 1.03x, F 1.01x, G 1.01x.
  - Compiled with AVX-512 allowed: **B** (`zstd-003`). Gain over A 20x, C 20x, D 1.17x, E 1.67x, F 1.19x, G 1.19x.
- shape: many values over a wide span: **A**. Gain over B 0.99-1.03x, C 0.98-1.00x, D 0.91-1.00x, E 0.87-1.04x, F 0.84-1.00x, G 1.00-1.05x. Slower than E in "wide noise: ns per block" (compiled with AVX-512), F in "wide noise: ns per block" (compiled with AVX-512). Nothing to gain: all versions are close together.
- Anything else: **F** (`astcenc-029`), the best over all measured cases without special needs.

## Notes

- The tests stack: all equal first (`astcenc-007`), then the table, then the search with a stop.
- Not exactly the same result: within the choice of parameters: the total error is the same, but another set with that error may be chosen.
