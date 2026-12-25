# Exponential line between two levels

Problem: An envelope goes from one level to another by equal ratios; work out each of its samples.

Search words: recurrence, audio, gain

## Versions

- **A**: the power function in single precision for each sample
- **B**: the power function in double precision for each sample
- **C** `kfr-027`: one running value, multiplied by the ratio at each sample, in double precision
- **D** `kfr-027`: the same in single precision. Not if long segments must stay exact.
- **E** `kfr-027`: eight running values, each multiplied by the ratio of eight steps, in double precision
- **F** `kfr-027`: the same in single precision. Not if long segments must stay exact.
- **G** `kfr-027`: eight running values in single precision, set anew from double precision every 64 samples
- **H** `soundtouch-008`: a table of the 64 ratios inside a block, and one running value for each block
- **I** `cmsisdsp-028`: a polynomial of the exponent for each sample. Not if a level can be below about 1e-38.
- **J** `v8-083`: a table of 64 entries and a short polynomial for each sample

## Go straight to

- size: segments of 64 samples:
  - Compiled for plain x86-64: **F** (`kfr-027`). Gain over A 14x, B 25x, C 2.2x, D 1.98x, E 1.57x, G 1.11x, H 2.8x, I 2.3x, J 4.8x.
    - If long segments must stay exact: **G** (`kfr-027`). Gain over A 13x, B 22x, C 2.0x, E 1.42x, H 2.5x, I 2.1x, J 4.3x.
  - Compiled with AVX-512 allowed: **I** (`cmsisdsp-028`). Gain over A 11x, B 20x, C 1.62x, D 1.47x, E 1.25x, F 1.21x, G 1.22x, H 2.1x, J 1.86x.
    - If a level can be below about 1e-38: **G** (`kfr-027`). Gain over A 9.3x, B 17x, C 1.33x, D 1.21x, E 1.02x, F 1.00x, H 1.74x, J 1.53x.
- size: segments of 4,800 samples or more: **H** (`soundtouch-008`). Gain over A 83-192x, B 140-354x, C 8.9-20x, D 9.3-20x, E 1.30-3.1x, F 1.26-2.6x, G 1.52-3.5x, I 4.2-11x, J 14-30x.
- Anything else: **H** (`soundtouch-008`), the best over all measured cases without special needs. Gain over A 5.0-192x.

## Notes

- Both levels must be above zero.
- Below about 1e-38 32-bit floats lose their digits, and the exponent bits that I writes leave their range.
- Not exactly the same result: within the rounding of the products: the versions in single precision drift in long segments.
