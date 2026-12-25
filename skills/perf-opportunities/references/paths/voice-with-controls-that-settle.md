# Voice with controls that settle

Problem: A smoothed control goes through a costly function (exponential, sine) for every sample.

Search words: control rate, linear interpolation, smoothing filter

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

- rate: the target changes once in thousands of blocks: **C** (`faust-012`). Gain over A 5.0-40x, B 2.5-34x, D 9.5-39x, E 0.86-1.92x, F 0.73-1.25x, G 0.97-3.5x, H 0.76-1.16x. Slower than E in "1000 voices, blocks of 64, target changes in one block in 5,000" (compiled with AVX-512), F in "1000 voices, blocks of 64, target changes in one block in 5,000" (compiled with AVX-512), H in "64 voices, blocks of 16, target changes in one block in 5,000" (compiled with AVX-512).
- rate: the target changes once in hundreds of blocks or more often: **F** (`faust-012` + `faust-076`). Gain over A 3.9-36x, B 4.2-32x, C 1.25-11x, D 6.8-35x, E 1.19-11x, G 1.02-3.2x, H 1.01-2.7x.
  - If each sample must have its own value: **H** (`faust-012` + `kfr-027`). Gain over A 2.5-34x, B 2.7-30x, C 1.23-6.0x, D 3.5-34x, E 1.13-8.1x.
    - If the result must be exact: **C** (`faust-012`). Gain over A 0.98-28x, B 1.05-24x.
- Anything else: **C** (`faust-012`), the best over all measured cases without special needs. Gain over A 0.98-40x.

## Notes

- See the path `smoother-of-a-control-value` if no costly function follows.
- The settled test must ask whether another step leaves the value exactly as it is; a tolerance would stop a value that still moves.
- The polynomial (D, E, H) is right only while its result is an ordinary number: limit the input first.
- F and G: a block that is no multiple of 16 needs a factor of its own for its last, shorter step.
- Not exactly the same result: within 2% of the largest output for F and G, within a hundred-thousandth of it for D, E and H, the same for B and C.
