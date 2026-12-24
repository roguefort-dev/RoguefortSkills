# Voice with controls that settle

Problem: A smoothed control goes through a costly function (exponential, sine) for every sample.

## Versions

- **A**: smoother and function run for each sample
- **B** `duckdb-094`: the function is called only if its input differs from the last one
- **C** `faust-012`: one test for each block; a settled control takes a loop without both
- **D** `cmsisdsp-028`: a polynomial in vector lanes instead of the library function
- **E** `faust-012` + `cmsisdsp-028`: settled test, else the polynomial
- **F** `faust-012` + `faust-076`: settled test, and steps of 16 samples while the control moves
- **G**: steps of 16 samples always
- **H** `faust-012` + `kfr-027`: settled test, else eight levels at once by a ratio

## Go straight to

- steps of 16 samples are fine enough: **F** (`faust-012` + `faust-076`). Faster than A 3.7-51x, B 2.5-33x, C 0.86-9.3x, D 4.5-38x, E 0.94-8.7x, G 0.96-5.0x, H 0.71-2.2x. Slower in some cases than C (most in "1 voices, blocks of 64, target changes in one block in 5,000", all instructions), H (most in "64 voices, blocks of 64, target changes in one block in 5,000", all instructions). If the target changes once in thousands of blocks, H is up to 1.4x faster.
- each sample must be exact: **H** (`faust-012` + `kfr-027`). Faster than A 2.5-54x, B 2.7-35x, C 0.96-7.1x, D 3.4-40x, E 1.0-6.5x.

## Notes

- The settled test must ask whether another step leaves the value exactly as it is; a tolerance would stop a value that still moves.
