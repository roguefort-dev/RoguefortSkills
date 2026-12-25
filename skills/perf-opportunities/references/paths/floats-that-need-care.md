# Floats that need care

Problem: Compute the logarithm of many floats, some of which may be zero, negative, infinite, not a number, or too small to be normal.

Search words: exponent, special case, frexp

## Versions

- **A**: one at a time; five tests before each logarithm
- **B** `fmt-029`: one at a time; a single range test, the five cases are told apart behind it
- **C** `sleef-011` + `ffmpeg-075`: a plain loop without branches: tiny numbers are scaled up first, masks put in the special results at the end
- **D**: 8 lanes; five compares and a repair for every vector. Needs AVX2.
- **E** `fmt-029`: 8 lanes; one range test and a repair for every vector. Needs AVX2.
- **F** `box2d-030`: 8 lanes; five compares, the repair is skipped if no lane needs it. Needs AVX2.
- **G** `fmt-029` + `box2d-030`: 8 lanes; one range test, the repair is skipped if no lane needs it. Needs AVX2.
- **H** `sleef-011` + `ffmpeg-075`: 8 lanes; tiny numbers are scaled up first, masks put in the special results at the end. Needs AVX2.
- **I** `highway-031`: 8 lanes; the caller promises that all numbers are normal and above zero, nothing is tested. Not if special numbers can occur. Needs AVX2.

## Go straight to

- hits: no special number in the data: **I** (`highway-031`). Gain over A 14-16x, B 13-15x, C 2.8-6.4x, D 2.6-3.1x, E 2.7-3.3x, F 1.33-1.56x, G 1.08-1.42x, H 1.78-1.90x.
  - If special numbers can occur: **G** (`fmt-029` + `box2d-030`). Gain over A 11-13x, B 11-12x, C 2.6-4.5x, D 2.2-2.4x, E 2.3-2.5x, F 1.10-1.22x, H 1.34-1.64x.
    - On a processor without AVX2: **C** (`sleef-011` + `ffmpeg-075`). Gain over A 2.4x, B 2.4x.
- hits: about 1 special number in 1,000: **G** (`fmt-029` + `box2d-030`). Gain over A 11-12x, B 10-12x, C 1.98-4.4x, D 2.2-2.3x, E 2.3-2.4x, F 1.13-1.21x, H 1.32-1.55x.
  - On a processor without AVX2: **C** (`sleef-011` + `ffmpeg-075`). Gain over A 2.5x, B 2.4x.
- hits: about 1 special number in 10: **H** (`sleef-011` + `ffmpeg-075`). Gain over A 7.8-8.0x, B 7.5-7.6x, C 1.13-3.2x, D 1.12-1.41x, E 1.28-1.53x, F 1.24-1.37x, G 1.11-1.53x.
  - On a processor without AVX2: **C** (`sleef-011` + `ffmpeg-075`). Gain over A 2.4x, B 2.3x.
- Anything else: **C** (`sleef-011` + `ffmpeg-075`), the best over all measured cases without special needs. Gain over A 2.4-7.1x.

## Notes

- See the path `special-floats-counted` if only the special numbers are looked for.
- Not exactly the same result: within rounding: special numbers give the same result.
