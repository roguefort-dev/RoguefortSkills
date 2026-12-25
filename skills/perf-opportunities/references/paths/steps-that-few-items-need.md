# Steps that few items need

Problem: Every particle goes through six steps, most of which only some particles need.

Search words: loop fission, mispredict

## Versions

- **A**: a branch for each step and particle
- **B** `duckdb-095`: eight particles at once go through all steps; after each operation a mask picks the old or the new value. Needs AVX2.
- **C** `duckdb-095` + `ispc-038`: the same, but a mask picks only where a value is kept, not for values used inside a step. Needs AVX2.
- **D** `embree-046` + `ispc-038`: before each step a test whether any of the eight particles needs it. Needs AVX2.
- **E** `zlibng-017` + `ispc-038`: that test stands only before the costly steps; the cheap ones always run. Needs AVX2.

## Go straight to

- rate: at most 1 in 10 particles needs a costly step: **D** (`embree-046` + `ispc-038`). Gain over A 8.1-17x, B 1.52-5.0x, C 1.27-4.1x, E 0.98-1.09x.
  - On a processor without AVX2: **A**.
- rate: half of the particles need one: **C** (`duckdb-095` + `ispc-038`). Gain over A 9.8-10x, B 1.18-1.21x, D 1.02-1.09x, E 1.05-1.12x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Work on groups of eight; the last particles need a group of their own that is filled up.
- A division by zero or a root of a negative number inside a hidden lane gives no wrong result, because the mask drops it, but it sets the error marks of the processor.
- With particles that need a step side by side, more groups are free of it than with the same number at random places.
- In A the compiler was kept from replacing the branches by selections or lanes. Look at what yours makes of the plain loop first.
