# Sums of numbers stored in 16 bits

Problem: A kernel adds up parts of 4,096 numbers of a long list of 32-bit floats, although 16 bits would hold each number well enough.

Search words: fp16, half precision, unpack2x16float

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: 32-bit floats in memory and in the sum
- **B** `vkfft-021`: vectors of 16-bit floats in memory, sums in 32 bits. Not exact.
- **C** `soundtouch-012`: vectors of 16-bit floats in memory, sums in 16 bits. Not if sums in 16 bits are not exact enough. Not exact.
- **D** `vkfft-021` + `ncnnvk-020`: two 16-bit floats in each 32-bit word, unpacked after the load, sums in 32 bits. Not exact.
- **E** `ncnnvk-020` + `soundtouch-012`: two in each word, sums in 16 bits. Not if sums in 16 bits are not exact enough. Not exact.

## Go straight to

- size: about half a million numbers, which the cache holds: **E** (`ncnnvk-020` + `soundtouch-012`). Gain over A 2.2x, B 1.37x, C 1.39x, D 1.12x.
  - If sums in 16 bits are not exact enough: **D** (`vkfft-021` + `ncnnvk-020`). Gain over A 1.96x, B 1.22x.
    - If the result must be exact: **A**.
- size: tens of millions of numbers, beyond the cache: **D** (`vkfft-021` + `ncnnvk-020`). Gain over A 1.93x, B 1.10x, C 1.08x, E 1.03x.
  - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `filter-over-numbers-stored-in-16-bits` if the kernel is a filter that writes a list.
- See the path `matrix-product-in-16-bits` if the kernel is a matrix product.
- The tested driver loads a vector of four 16-bit floats number by number, but a pair of words at once.
- 16-bit floats end at 65,504 and have about three decimal digits.
- Not exactly the same result: within the rounding of the numbers to 16 bits; sums in 16 bits have a far larger error.
