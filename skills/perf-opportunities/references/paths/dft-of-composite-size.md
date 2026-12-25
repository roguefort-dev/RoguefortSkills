# Dft of composite size

Problem: Compute the discrete Fourier transform of P x Q complex 32-bit floats.

Search words: fft, twiddle, prime factor, four-step, butterfly

## Versions

- **A**: two stages, each with a general routine that sums over all inputs for each output
- **B** `liquiddsp-012`: a plan splits the size again and again down to kernels for 2, 3, 4 and 5
- **C** `opus-085`: a function for this one size: its stages are known to the compiler, real and imaginary parts lie apart, so that the loops become vectors. Not if the size is only known at run time.

## Go straight to

- size: any: **C** (`opus-085`). Gain over A 10-25x, B 2.3-2.7x.
  - If the size is only known at run time: **B** (`liquiddsp-012`). Gain over A 4.6-9.8x.

## Notes

- See the path `transform-whose-length-has-an-odd-factor` if the size is 3 or 5 times a power of two, and a fast transform for powers of two exists.
- See the path `small-transform-of-any-length` if the length is short and has no useful factors.
- C stands for a kernel for each size that is used; send other sizes to the plan.
- C leaves the result as two arrays, real and imaginary parts. The time holds the splitting of the input, but not joining the result to pairs again.
- The sizes measured have only the factors 2, 3 and 5. A large prime factor needs another method.
- Not exactly the same result: within rounding.
