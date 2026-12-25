# Error function of array

Problem: The error function of every number of a list, for numbers from 0 on.

Search words: erf, exponent, blend

## Versions

- **A**: a short formula times the exponential of the library
- **B**: the same with a short exponential of its own
- **C**: the same with 4 lanes written by hand. Needs AVX2.
- **D** `sleef-006`: one polynomial, squared four times, and a division; no exponential
- **E** `sleef-006`: the same with 4 lanes written by hand. Needs AVX2.
- **F** `sleef-006` + `highway-039`: the polynomial is evaluated in pairs instead of as one chain
- **G** `sleef-006` + `highway-039`: the same with 4 lanes written by hand. Needs AVX2.
- **H**: a polynomial for each of three ranges, chosen by branches
- **I** `ffmpeg-075`: all three polynomials are worked out, then one result is selected
- **J** `ffmpeg-075`: the same with 4 lanes written by hand. Needs AVX2.
- **K** `kfr-019`: each coefficient is selected by the range, then one polynomial runs
- **L** `kfr-019`: the same with 4 lanes written by hand. Needs AVX2.
- **M** `kfr-019`: the coefficients come from a small array by the number of the range
- **N** `kfr-019`: 4 lanes; the coefficients come from a shuffle inside a register. Needs AVX2.
- **O** `kfr-019`: the coefficients of all ranges stand in one table that is read by index
- **P** `kfr-019`: 4 lanes; the coefficients come from a gather. Needs AVX2.

## Go straight to

- use: a list: **E** (`sleef-006`). Gain over A 6.9-8.2x, B 1.29-4.7x, C 1.37-1.56x, D 0.93-2.7x, F 0.98-2.2x, G 0.97-0.99x, H 2.4-16x, I 1.63-7.2x, J 1.94-2.1x, K 1.72-7.6x, L 1.87-2.3x, M 6.8-7.3x, N 1.82-2.4x, O 3.7-7.2x, P 6.9-7.6x.
  - On a processor without AVX2: **F** (`sleef-006` + `highway-039`). Gain over A 3.6-3.8x, B 2.1-2.2x, D 1.21-1.28x, H 1.96-7.5x, I 3.2-3.4x, K 3.4-3.5x, M 3.1-3.3x, O 3.1-3.4x.
- use: each number waits for the result before it; shape: numbers from 0 to 5:
  - Compiled for plain x86-64: **F** (`sleef-006` + `highway-039`). Gain over A 1.22x, B 1.25x, D 1.37x, H 1.53x, I 1.20x, K 1.31x, M 1.41x, O 1.43x.
  - Compiled with AVX-512 allowed: **I** (`ffmpeg-075`). Gain over A 1.44x, B 1.15x, D 1.33x, F 1.11x, H 1.47x, K 1.14x, M 1.32x, O 1.35x.
- use: each number waits for the result before it; shape: most numbers below 1:
  - Compiled for plain x86-64: **F** (`sleef-006` + `highway-039`). Gain over A 1.23x, B 1.26x, D 1.38x, H 1.11x, I 1.21x, K 1.32x, M 1.42x, O 1.44x.
  - Compiled with AVX-512 allowed: **H**. Gain over A 1.56x, B 1.25x, D 1.45x, F 1.20x, I 1.07x, K 1.24x, M 1.43x, O 1.45x.
- Anything else: **F** (`sleef-006` + `highway-039`), the best over all measured cases without special needs. Gain over A 1.22-7.5x.

## Notes

- The error is absolute: results for numbers close to 0 have few right digits in all versions.
- For a negative number take the value without its sign and give the result the sign back.
- B and C are wrong for numbers above about 26, where their exponential leaves its range.
- The versions with three polynomials give 1 for a number that is not a number.
- Without AVX the compiler can turn the selects of K into branches; write them with masks.
- Not exactly the same result: within an absolute error of 0.0000004, for each version.
