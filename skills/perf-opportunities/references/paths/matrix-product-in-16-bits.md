# Matrix product in 16 bits

Problem: Multiply two matrices on a graphics processor whose numbers may be rounded to 16-bit floats; the result has 32-bit floats.

Search words: fp16, half precision, float16, cooperative matrix

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: 32-bit floats everywhere; each lane loads for itself and computes 4 by 4 results
- **B** `ncnnvk-039`: 32-bit floats everywhere; tiles of 32 by 32 go through shared memory
- **C** `vkfft-021`: as A, with inputs in 16 bits and all arithmetic in 32 bits. Not exact.
- **D** `ncnnvk-039` + `vkfft-021`: as B, with inputs in 16 bits; shared memory and arithmetic have 32 bits. Not exact.
- **E** `filament-115`: as A, with inputs, products and sums in 16 bits. Not if sums in 16 bits are not exact enough. Not exact.
- **F** `ncnnvk-039` + `filament-115`: as B, with inputs, shared memory, products and sums in 16 bits. Not if sums in 16 bits are not exact enough. Not exact.
- **G** `vkfft-021` + `ncnnvk-020`: as C, but the inputs are bound as 32-bit words and unpacked. Not exact.
- **H** `ncnnvk-039` + `vkfft-021` + `ncnnvk-020`: as D, but the inputs are bound as 32-bit words and unpacked. Not exact.
- **I** `filament-115` + `ncnnvk-020`: as E, but the inputs are bound as 32-bit words and unpacked. Not if sums in 16 bits are not exact enough. Not exact.
- **J** `ncnnvk-039` + `filament-115` + `ncnnvk-020`: as F, but the inputs are bound as 32-bit words and unpacked. Not if sums in 16 bits are not exact enough. Not exact.
- **K** `ncnnvk-039` + `vkfft-021` + `ncnnvk-020`: as H, and shared memory holds 16-bit floats too; the sums have 32 bits. Not exact.
- **L** `filament-091`: the matrix instruction of the device with tiles of 16 by 16, inputs in 16 bits, sums in 32 bits. Not if the device has no cooperative matrices. Not exact.
- **M** `filament-091`: the same with 2 by 2 such tiles in a subgroup. Not if the device has no cooperative matrices. Not exact.
- **N** `filament-115`: the same with sums in 16 bits; its result has 16 bits too. Not if sums in 16 bits are not exact enough. Not if the device has no cooperative matrices. Not exact.

## Go straight to

- shape: all sides of about 500: **F** (`ncnnvk-039` + `filament-115`). Gain over A 2.3x, B 1.56x, C 2.7x, D 1.66x, E 2.7x, G 2.3x, H 1.62x, I 2.3x, J 0.91x, K 1.33x, L 2.2x, M 1.78x, N 3.4x.
  - If sums in 16 bits are not exact enough: **K** (`ncnnvk-039` + `vkfft-021` + `ncnnvk-020`). Gain over A 1.77x, B 1.18x, C 1.99x, D 1.25x, G 1.75x, H 1.22x, L 1.68x, M 1.34x.
    - If the result must be exact: **B** (`ncnnvk-039`). Gain over A 1.50x.
- shape: a left matrix of about 2,000 x 2,000: **K** (`ncnnvk-039` + `vkfft-021` + `ncnnvk-020`). Gain over A 4.4x, B 1.55x, C 3.9x, D 1.59x, E 3.9x, F 1.19x, G 6.4x, H 1.57x, I 5.6x, J 1.34x, L 2.3x, M 1.93x, N 2.5x.
  - If the result must be exact: **B** (`ncnnvk-039`). Gain over A 2.9x.
- Anything else: **B** (`ncnnvk-039`), the best over all measured cases without special needs. Gain over A 1.50-2.9x.

## Notes

- See the path `matrix-product` if the numbers must keep 32 bits.
- See the path `sums-of-numbers-stored-in-16-bits` if the kernel only adds up a list.
- The longer the inner side, the larger the error of sums in 16 bits. They also overflow above 65,504.
- Not exactly the same result: within the rounding of the inputs to 16 bits; with sums in 16 bits the error is more than ten times as large.
