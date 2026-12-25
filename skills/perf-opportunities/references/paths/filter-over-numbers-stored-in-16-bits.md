# Filter over numbers stored in 16 bits

Problem: A kernel runs a filter with 16 coefficients over a long list of 32-bit floats and writes a list, although 16 bits would hold the numbers well enough.

Search words: fp16, half precision, unpack2x16float, fir

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: 32-bit floats in memory and in the arithmetic
- **B** `vkfft-021`: vectors of 16-bit floats in memory, arithmetic in 32 bits. Not exact.
- **C** `filament-115`: vectors of 16-bit floats in memory, arithmetic in 16 bits. Not if arithmetic in 16 bits is not exact enough. Not exact.
- **D** `vkfft-021` + `ncnnvk-020`: two 16-bit floats in each 32-bit word, unpacked after the load and packed before the store; arithmetic in 32 bits. Not exact.
- **E** `ncnnvk-020` + `filament-115`: two in each word, arithmetic in 16 bits. Not if arithmetic in 16 bits is not exact enough. Not exact.

## Go straight to

- size: any: **D** (`vkfft-021` + `ncnnvk-020`). Gain over A 1.74-8.6x, B 2.4-2.6x, C 2.4-2.6x, E 0.98-0.99x.
  - If the result must be exact: **A**.

## Notes

- See the path `sums-of-numbers-stored-in-16-bits` if the kernel only adds up the list.
- See the path `matrix-product-in-16-bits` if the kernel is a matrix product.
- The tested driver loads a vector of four 16-bit floats number by number, but a pair of words at once. In the cache B and C were therefore slower than A.
- Two lanes must not write the two halves of one word. Here each lane writes four numbers.
- Not exactly the same result: within the rounding of input and output to 16 bits; arithmetic in 16 bits adds more error.
