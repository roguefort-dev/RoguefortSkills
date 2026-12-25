# Difference that needs one more bit

Problem: Compute the differences of two channels and tell whether all of them fit the width of a sample.

Search words: side channel, min/max, magnitude, flac

## Versions

- **A**: each difference is compared with both limits; the first that does not fit ends the loop
- **B**: each difference is moved up and tested with one mask; the first that does not fit ends the loop
- **C**: a flag is cleared by the two comparisons for each item, the loop goes to its end
- **D** `opus-065`: the bits outside of the range are joined with OR and tested once after the loop
- **E** `opus-065`: the smallest and the largest difference are kept and tested once after the loop
- **F** `ffmpeg-085` + `memchr-021`: the bits are joined with OR and tested after every 64 items
- **G** `seastar-085`: the format keeps one bit more, nothing is tested. Not if the format has no room for one more bit.

## Go straight to

- rate: nearly all blocks fit:
  - Compiled for plain x86-64: **G** (`seastar-085`). Gain over A 8.8x, B 8.8x, C 6.7x, D 1.14x, E 1.98x, F 1.36x.
    - If the format has no room for one more bit: **D** (`opus-065`). Gain over A 7.7x, B 7.7x, C 5.9x, E 1.74x, F 1.20x.
  - Compiled with AVX-512 allowed: **D** (`opus-065`). Gain over A 8.5x, B 8.5x, C 6.2x, E 1.05x, F 1.13x, G 1.16x.
- rate: many blocks do not fit: **F** (`ffmpeg-085` + `memchr-021`). Gain over A 2.6-5.7x, B 3.0-6.4x, C 7.0-225x, D 1.18-40x, E 1.20-64x, G 1.14-39x.
- Anything else: **F** (`ffmpeg-085` + `memchr-021`), the best over all measured cases without special needs. Gain over A 2.6-7.5x.

## Notes

- See the path `sum-of-magnitudes-with-a-limit` if numbers are summed and each one has a limit.
- See the path `sum-of-many-long-numbers` if many long numbers are added up.
- If a block does not fit, the output holds unusable values: throw it away.
- The differences themselves must fit the type of the loop: 32-bit lanes for samples of up to 31 bits.
- Not exactly the same result: within the case that a difference does not fit: G stores it with one more bit, the others report it.
