# Filter before a gain of zero

Problem: Filter a block of samples, then multiply it by the gain of its channel.

Search words: resample, single pass, fir, mixer

## Versions

- **A**: filter, then multiply
- **B** `ppsspp-086`: filter, then fill or copy if the gain is 0 or 1. Not if samples can be NaN or infinite.
- **C** `ppsspp-086` + `duckstation-297`: the filter is left out while the gain is 0; its last inputs are still stored. Not if the filter uses its own earlier output. Not if samples can be NaN or infinite.

## Go straight to

- rate: hardly any gain is 0: **A**. Gain over B 0.99-1.00x, C 0.99x.
- rate: a third or more of the gains are 0: **C** (`ppsspp-086` + `duckstation-297`). Gain over A 1.28-1.64x, B 1.22-1.53x.
  - If the filter uses its own earlier output:
    - Compiled for plain x86-64: **A**. Gain over B 0.98-0.99x.
    - Compiled with AVX-512 allowed: **B** (`ppsspp-086`). Gain over A 1.09-1.15x.
      - If samples can be NaN or infinite: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `gains-that-are-mostly-neutral` if the samples are there already.
- Not exactly the same result: within the sign of zero.
