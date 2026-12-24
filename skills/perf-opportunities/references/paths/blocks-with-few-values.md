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

- a mixture of blocks, or blocks with few values: **G** (`astcenc-029` + `zstd-003`). Faster than A 1.87-5.1x, B 0.95-1.04x, C 1.6-5.1x, D 1.22-5.1x, E 0.98-1.43x, F 0.96-1.45x.
- most blocks have all values equal: **C** (`astcenc-007`). Faster than A 44-120x, B 2.9-6.9x, D 3.7-4.5x, E 4.6-5.3x, F 3.8-4.5x, G 3.8-4.5x.
- spans that the exact path always covers: **D** (`brotli-025`). Faster than A 44x, B 1.77x, C 44x, E 1.03x, F 1.01x, G 1.01x. With AVX2 or better the search that stops at error 0 is as good.
- wide noise only: **A** (as described above). Faster than B 0.99-1.03x, C 0.98-1.0x, D 0.91-1.0x, E 0.87-1.04x, F 0.84-1.0x, G 1.0-1.04x. Slower in some cases than E (most in "wide noise", all instructions), F (most in "wide noise", all instructions). Nothing to gain, all versions are within a few percent of each other.

## Notes

- The tests stack: all equal first (`astcenc-007`), then the table, then the search with a stop.
