# Order of the steps of a transform

Problem: Work out a Fourier transform whose length is a power of two.

Search words: fft, radix-4, split radix, twiddle, recursion

## Versions

- **A**: a function calls itself for the even and the odd samples and joins the halves
- **B** `ffmpeg-286`: from the smallest parts upwards: one pass over all data for each size
- **C** `ffmpeg-286`: from the smallest parts upwards, but two halves are joined as soon as both are done
- **D**: in place from the largest parts downwards, then the results are put in order
- **E** `kfr-052`: each pass goes from one buffer into the other and moves the numbers a step towards their place
- **F** `ffmpeg-275`: a function calls itself for one half and two quarters (split radix)

## Go straight to

- size: up to about 1,000 numbers: **D**. Gain over A 2.2-2.4x, B 1.05-1.28x, C 1.45-1.95x, E 1.18-1.24x, F 1.45-1.82x.
- size: about 16,000 numbers: **E** (`kfr-052`). Gain over A 1.69-1.90x, B 1.22-1.41x, C 1.22-1.43x, D 1.11-1.12x, F 1.41-1.45x.
- size: a million numbers: **E** (`kfr-052`). Gain over A 1.74-2.0x, B 1.52-1.97x, C 1.43-1.63x, D 1.70-1.91x, F 1.52-1.90x.
- Anything else: **E** (`kfr-052`), the best over all measured cases without special needs. Gain over A 1.69-2.0x.

## Notes

- See the path `transform-split-into-steps` if the choice of the steps is to be measured on the machine.
- See the path `rotation-factors-from-a-table` if the question is where the factors come from.
- See the path `corner-of-a-transform` if only a part of the results is wanted.
- E needs a second buffer as large as the data while it works. A, B, C and F write into another buffer than they read; D is the only one that works in place.
- Real and imaginary parts lay in lists of their own, so that the compiler could use lanes in every version.
- F needs fewer multiplications. It was ahead of A, the other version that calls itself, in all cases but a million numbers with AVX-512 allowed; it was never clearly ahead of B, which goes pass after pass.
- In all versions the steps that join parts of 2 to 16 numbers were compiled for their fixed length. With a length known only at run time nearly all versions were slower, F by far the most with AVX-512 allowed.
- Not exactly the same result: within rounding.
