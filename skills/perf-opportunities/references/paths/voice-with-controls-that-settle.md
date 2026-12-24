# Voice with controls that settle

Problem: A smoothed control goes through a costly function (exponential, sine) for every sample.

## Versions

- **A**: smoother and function run for each sample
- **B** `duckdb-094`: the function is called only if its input differs from the last one
- **C** `faust-012`: one test for each block; a settled control takes a loop without both
- **D** `cmsisdsp-028`: a polynomial in vector lanes instead of the library function. Not exact.
- **E** `faust-012` + `cmsisdsp-028`: settled test, else the polynomial. Not exact.
- **F** `faust-012` + `faust-076`: settled test, and steps of 16 samples while the control moves. Not if each sample must have its own value.
- **G**: steps of 16 samples always. Not if each sample must have its own value.
- **H** `faust-012` + `kfr-027`: settled test, else eight levels at once by a ratio. Not exact.

## Go straight to

- rate: the target changes once in thousands of blocks: **H** (`faust-012` + `kfr-027`). Gain over A 5.1-54x, B 2.7-35x, C 0.96-1.57x, D 9.0-40x, E 1.00-1.56x, F 0.94-1.40x, G 1.06-5.3x.
  - If the result must be exact: **C** (`faust-012`). Gain over A 4.8-43x, B 2.4-28x, F 0.80-1.16x, G 1.00-4.2x. Slower than F in "1000 voices, blocks of 64, target changes in one block in 5,000" (compiled for plain x86-64).
- rate: the target changes once in hundreds of blocks or more often: **F** (`faust-012` + `faust-076`). Gain over A 3.7-43x, B 4.0-29x, C 1.22-9.3x, D 4.5-32x, E 1.21-8.7x, G 0.96-4.3x, H 0.85-2.2x. Slower than H in "64 voices, blocks of 64, target changes in one in 200" (compiled with AVX-512).
  - If each sample must have its own value: **H** (`faust-012` + `kfr-027`). Gain over A 2.5-43x, B 2.7-29x, C 1.35-7.1x, D 3.4-32x, E 1.29-6.5x.
    - If the result must be exact: **C** (`faust-012`). Gain over A 0.93-27x, B 1.00-18x.
- Anything else: **C** (`faust-012`), the best over all measured cases without special needs.

## Notes

- See the path `smoother-of-a-control-value` if no costly function follows.
- The settled test must ask whether another step leaves the value exactly as it is; a tolerance would stop a value that still moves.
- The polynomial (D, E, H) is right only while its result is an ordinary number: limit the input first.
- F and G: a block that is no multiple of 16 needs a factor of its own for its last, shorter step.
- Not exactly the same result: within 2% of the largest output for F and G, within a hundred-thousandth of it for D, E and H, the same for B and C.
