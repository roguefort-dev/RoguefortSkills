# Blocks with few values

Problem: Search the best parameters for many small blocks, some of which are simple (all equal, or a narrow range of values).

Search words: texture compression, bc1, astc

## Versions

- **A**: the full search for every block
- **B** `zstd-003`: the search stops when a candidate has no error
- **C** `astcenc-007`: blocks with all values equal get their answer directly
- **D** `brotli-025`: blocks with a narrow span take an exact path
- **E** `astcenc-029`: exact answer from a table of small ranges, tried until the first miss
- **F** `astcenc-029`: the same, all values looked up
- **G** `astcenc-029` + `zstd-003`: table first, then a search that stops at error 0

## Go straight to

- shape: a mixture of blocks, or two or three values far apart: **B** (`zstd-003`). Gain over A 1.91-4.9x, C 1.64-4.9x, D 1.25-4.9x, E 0.99-1.51x, F 0.97-1.47x, G 0.95-1.07x.
- shape: all values of a block equal: **C** (`astcenc-007`). Gain over A 44-110x, B 2.9-6.3x, D 3.8-4.1x, E 4.2-5.3x, F 3.8-4.2x, G 3.8-4.1x.
- shape: several values within a span that the exact path always covers:
  - Compiled for plain x86-64: **D** (`brotli-025`). Gain over A 44x, B 1.76x, C 44x, E 1.03x, F 1.01x, G 1.01x.
  - Compiled with AVX-512 allowed: **B** (`zstd-003`). Gain over A 20x, C 20x, D 1.17x, E 1.67x, F 1.19x, G 1.19x.
- shape: many values over a wide span: Nothing to gain: all versions are close together.
  - Compiled for plain x86-64: **A**. Gain over B 0.99-1.01x, C 0.99-1.00x, D 0.99x, E 0.97-1.01x, F 0.96-1.00x, G 1.00-1.02x.
  - Compiled with AVX-512 allowed: **F** (`astcenc-029`). Gain over A 1.01-1.21x, B 1.00-1.24x, C 1.00-1.18x, D 0.98-1.09x, E 1.03x, G 1.01-1.25x.
- Anything else: **F** (`astcenc-029`), the best over all measured cases without special needs. Gain over A 1.00-43x.

## Notes

- The tests stack: all equal first (`astcenc-007`), then the table, then the search with a stop.
- Not exactly the same result: within the choice of parameters: the total error is the same, but another set with that error may be chosen.
