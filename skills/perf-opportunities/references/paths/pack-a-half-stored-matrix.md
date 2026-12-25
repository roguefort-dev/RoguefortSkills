# Pack a half stored matrix

Problem: Copy a symmetric matrix, of which only one half is stored, into strips of 8 rows for a kernel.

Search words: triangular, transpose, cache blocking, gemm

## Versions

- **A**: the missing half is filled in in a full copy first, and the strips are cut from that
- **B** `openblas-055`: the strips are written directly; a test for each item says whether it comes from its own place or from the mirrored one
- **C** `openblas-055`: the same, but each strip is cut at the diagonal, so that the test is needed only in the small block on it
- **D** `openblas-055` + `cmsisdsp-039`: the same, and the mirrored part is turned in blocks of 4 x 4 in registers
- **E** `eigen-095`: both halves are always stored, and the strips are cut from the full matrix. Takes more memory.

## Go straight to

- size: about 16 rows: **E** (`eigen-095`). Gain over A 4.6-4.9x, B 4.4-4.6x, C 3.4-4.7x, D 3.0-3.4x.
  - If memory is tight: **D** (`openblas-055` + `cmsisdsp-039`). Gain over A 1.44-1.53x, B 1.36-1.47x, C 1.14-1.37x.
- size: about 128 rows: **D** (`openblas-055` + `cmsisdsp-039`). Gain over A 4.2-4.7x, B 3.4x, C 1.11-1.42x, E 0.98-1.00x.
- size: 500 rows or more: **C** (`openblas-055`). Gain over A 7.9-8.4x, B 1.71-2.7x, D 0.97-1.03x, E 1.20-1.60x.
- Anything else: **D** (`openblas-055` + `cmsisdsp-039`), the best over all measured cases without special needs. Gain over A 1.44-8.6x.

## Notes

- With complex numbers the mirrored item of a Hermitian matrix must also be conjugated.
- E must change both halves together.
- The number of rows was always a multiple of 8. Else fill up the last strip, and give D a plain loop for the columns that are left over after groups of 4.
