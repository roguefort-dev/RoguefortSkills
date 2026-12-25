# Transform of a prime length

Problem: Work out the complete Fourier transform of complex numbers whose count is a prime, for which each output is a sum over all inputs.

Search words: dft, rader, bluestein, chirp, cyclic convolution

## Versions

- **A** `opencv-050`: one row of factors; for output k the index grows by k and starts over at the end; one output after the other
- **B** `opencv-050`: the same for 8 outputs at a time
- **C**: a table with a row of factors for each input; all outputs grow together. Takes more memory.
- **D** `opencv-050` + `opus-056`: inputs from both ends are added and subtracted first, and each sum serves two outputs; one row of factors
- **E** `opus-056`: the same with a table for half of the inputs and half of the outputs. Takes more memory.
- **F** `liquiddsp-011`: inputs in the order of powers of a generator: a cyclic convolution of the length minus one, by two fast transforms of just that length. Not if the length minus one has a prime factor above 7.
- **G** `liquiddsp-011`: the same, padded with zeros to a power of two
- **H** `kfr-003`: multiplied by a chirp and convolved with one, padded to the next power of two
- **I** `kfr-003` + `vkfft-004`: the same, padded to the next length that has only the factors 2, 3, 5 and 7
- **J** `kfr-003` + `vkfft-004`: the same, padded to the length that was fastest when the plan was made, among those with small factors and the next power of two

## Go straight to

- size: about 7: **C**. Gain over A 1.48-1.50x, B 1.45-1.78x, D 1.42-1.67x, E 1.10-1.21x, F 3.9-4.2x, G 5.4-5.7x, H 5.5-5.7x, I 5.2-5.7x, J 5.2-5.5x.
  - If memory is tight: **A** (`opencv-050`). Gain over B 0.98-1.19x, D 0.96-1.12x, F 2.6-2.8x, G 3.6-3.8x, H 3.7-3.8x, I 3.5-3.8x, J 3.5-3.7x.
- size: about 13 to 61: **E** (`opus-056`). Gain over A 2.5-13x, B 2.3-10x, C 1.16-2.2x, D 1.14-2.9x, F 1.43-3.5x, G 1.99-4.9x, H 1.94-5.9x, I 2.1-4.4x, J 1.93-4.4x.
  - If memory is tight: **D** (`opencv-050` + `opus-056`). Gain over A 1.86-4.4x, B 2.0-3.6x, F 0.60-2.9x, G 0.78-4.3x, H 0.80-5.1x, I 0.72-3.7x, J 0.76-3.7x. Slower than F in "length 61" (compiled with AVX-512), G in "length 61" (compiled with AVX-512), H in "length 61" (compiled with AVX-512), I in "length 61" (compiled with AVX-512), J in "length 61" (compiled with AVX-512).
- size: about 127:
  - Compiled for plain x86-64: **F** (`liquiddsp-011`). Gain over A 14x, B 9.4x, C 3.2x, D 2.8x, E 1.26x, G 1.34x, H 1.28x, I 1.28x, J 1.28x.
    - If the length minus one has a prime factor above 7: **H** (`kfr-003`). Gain over A 11x, B 7.3x, C 2.5x, D 2.2x, E 0.98x, G 1.04x, I 1.00x, J 1.00x.
  - Compiled with AVX-512 allowed: **E** (`opus-056`). Gain over A 19x, B 17x, C 1.68x, D 4.3x, F 1.32x, G 1.50x, H 1.39x, I 1.38x, J 1.41x.
    - If memory is tight: **H** (`kfr-003`). Gain over A 14x, B 12x, D 3.1x, F 0.95x, G 1.08x, I 0.99x, J 1.01x.
- size: about 250 or more; shape: the length minus one has only the factors 2, 3, 5 and 7: **F** (`liquiddsp-011`). Gain over A 41-1673x, B 27-1223x, C 4.7-26x, D 7.7-336x, E 2.4-8.5x, G 1.41-2.3x, H 1.28-3.4x, I 1.71-2.5x, J 1.28-2.4x.
  - If the length minus one has a prime factor above 7: **G** (`liquiddsp-011`). Gain over A 22-810x, B 15-592x, C 2.8-17x, D 4.2-163x, E 1.45-5.6x, H 0.91-1.87x, I 0.81-1.39x, J 0.72-1.30x. Slower than I in "length 10501" (compiled for plain x86-64), J in "length 10501" (compiled for plain x86-64).
- size: thousands; shape: the length minus one has a large prime factor: **J** (`kfr-003` + `vkfft-004`). Gain over A 696-1198x, B 484-880x, D 135-236x, G 1.59-1.63x, H 1.49-1.55x, I 1.13-1.23x.
- Anything else: **G** (`liquiddsp-011`), the best over all measured cases without special needs. Gain over A 0.26-810x. Slower than A in "length 7" (compiled for plain x86-64).

## Notes

- See the path `small-transform-of-any-length` if the numbers are real and only the real part is wanted.
- See the path `dft-of-composite-size` if the length is a product of small factors.
- See the path `transform-of-awkward-length-on-the-device` if a graphics processor computes many of them.
- Tables and plans were made before the clock started. J tries out several lengths for its plan, which pays only if the plan is used many times.
- C and E were measured up to a length of about 1,000. Their tables grow with the square of the length.
- For lengths in the thousands the direct sums are also less exact than the convolutions.
- Not exactly the same result: within rounding.
