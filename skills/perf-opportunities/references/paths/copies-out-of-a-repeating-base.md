# Copies out of a repeating base

Problem: Write a text as copies out of an older version and new bytes, where the older version may repeat itself a lot.

Search words: hash chain, delta compression, lz77

## Versions

- **A**: every place of the base with the same hash is tried, and a match ends at the limit of one record
- **B** `zstd-015`: at most 64 places for each hash, evenly spread
- **C** `zstd-015`: at most 8 places for each hash
- **D** `git-004`: all places, but a match is followed to its real end and then cut into records
- **E** `zstd-015` + `git-004`: 64 places and matches to the real end
- **F** `zstd-015` + `git-004` + `lz4-004`: the same, and the place behind the last copy is tried first
- **G** `zstd-015` + `git-004` + `zstd-021`: 64 places, real end, and the steps grow while nothing is found
- **H** `libdeflate-070` + `git-004`: four places in the bucket itself, older ones fall out; matches to the real end

## Go straight to

- shape: source text; use: the time counts:
  - Compiled for plain x86-64: **H** (`libdeflate-070` + `git-004`). Gain over A 1.18-1.56x, B 2.5-2.8x, C 2.6-2.9x, D 1.14x, E 2.5-2.6x, F 2.5-2.6x, G 2.5-2.6x.
  - Compiled with AVX-512 allowed: **D** (`git-004`). Gain over A 1.03-1.44x, B 2.3-2.6x, C 2.4-2.8x, E 2.3-2.5x, F 2.3-2.4x, G 2.4x, H 1.01-1.04x.
- shape: tables with many equal rows and zeros; use: the time counts: **H** (`libdeflate-070` + `git-004`). Gain over A 9.3-58x, B 2.5-3.6x, C 1.11-1.15x, D 43-58x, E 3.0-3.7x, F 1.70-1.84x, G 3.0-3.6x. The difference gets clearly longer: see the next case if its size counts.
- shape: tables with many equal rows and zeros; use: the size of the difference counts (lowest share): **D** (`git-004`). Gain over A 1.00-1.18x, B 1.12-1.24x, C 1.29-1.32x, E 1.05-1.12x, F 1.00-1.01x, G 1.05-1.12x, H 1.80-3.0x.
- shape: source text; use: the size of the difference counts (lowest share): **F** (`zstd-015` + `git-004` + `lz4-004`). Gain over A 1.03-1.78x, B 1.03-1.78x, C 1.04-1.79x, D 1.01-1.03x, E 1.01-1.03x, G 1.04-1.17x, H 1.01-1.04x.
- shape: nothing in common (random bytes): **G** (`zstd-015` + `git-004` + `zstd-021`). Gain over A 10-11x, B 11-12x, C 11-12x, D 10-11x, E 11-12x, F 11-12x, H 11-13x.
- Anything else: **G** (`zstd-015` + `git-004` + `zstd-021`), the best over all measured cases without special needs. Gain over A 0.43-16x. Slower than A in "source text, records up to 65535" (compiled with AVX-512).

## Notes

- A good middle for tables is F: nearly the smallest difference in a fraction of the time of A.
- Not exactly the same result: within the size of the difference: it always gives the same text back.
