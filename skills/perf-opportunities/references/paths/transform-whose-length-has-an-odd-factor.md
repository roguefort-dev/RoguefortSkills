# Transform whose length has an odd factor

Problem: Fourier transform of complex numbers whose count is 3 or 5 times a power of two.

Search words: radix-3, radix-5, twiddle, butterfly, mixed radix

## Versions

- **A**: one recursive function for any factor, with loops over the factor and one table of rotations
- **B**: 3 or 5 fast transforms of a power of two over every third or fifth number; then rotations and a fixed step for 3 or 5. Not if there is no room for tables made once for each length.
- **C** `ffmpeg-282` + `opus-009`: an index list picks the numbers so that no rotations are needed: small steps for 3 or 5 first, then the fast transforms, then a second index list. Not if there is no room for tables made once for each length.

## Go straight to

- size: 3 times a power of two: **B**. Gain over A 7.8-13x, C 1.38-1.55x.
  - If there is no room for tables made once for each length: **A**.
- size: 5 times a power of two: **B**. Gain over A 5.4-9.4x, C 0.96-1.09x. B and C are about equally fast.
  - If there is no room for tables made once for each length: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `dft-of-composite-size` if the size is fixed when the program is built, or has more than one odd factor.
- See the path `factors-of-every-pass` if the length is a power of two, and the factors of each pass are to be read faster.
- The index lists of C work only if the two factors have no common divisor.
- Both B and C use the same fast transform for the power of two, with real and imaginary parts in separate arrays.
- Not exactly the same result: within rounding.
