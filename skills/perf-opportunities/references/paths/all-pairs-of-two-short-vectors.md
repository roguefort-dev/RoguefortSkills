# All pairs of two short vectors

Problem: Step by step, multiply each of 4 (or 8) numbers by each of 4 (or 8) others, and add the products to a square of sums.

Search words: rotate, fused multiply-add, outer product, micro-kernel

## Versions

- **A**: plain loops
- **B**: each of the second numbers is loaded and spread over a register, then one multiply-add
- **C**: the second numbers are loaded once; a shuffle spreads each lane over a register
- **D** `openblas-050`: both are loaded once; the second is rotated by one place between the multiplications, and the sums are put in order at the end
- **E** `openblas-050`: the same for 8 numbers, rotated across the whole register. Needs AVX2.
- **F** `openblas-050` + `ffmpeg-158`: the same for 8 numbers, rotated inside each half, and the halves swapped once. Needs AVX2.

## Go straight to

- shape: 4 by 4: **A**. Gain over B 0.84-1.05x, C 0.87-1.05x, D 0.85-1.06x. Slower than B in "4 by 4, 4 steps" (compiled with AVX-512), C in "4 by 4, 4 steps" (compiled with AVX-512), D in "4 by 4, 1024 steps" (compiled for plain x86-64).
- shape: 8 by 8: **B**. Gain over A 1.33-2.0x, E 0.98-1.19x, F 0.94-1.09x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.95-2.0x.

## Notes

- The squares of 8 were measured with AVX2 and fused multiply-add only, for all versions.
- The rotated sums lie along diagonals: they must be put in order before anybody reads them, which costs most when there are few steps.
- Not exactly the same result: within rounding: a version with fused multiply-add rounds once for each step, the plain loops round twice.
