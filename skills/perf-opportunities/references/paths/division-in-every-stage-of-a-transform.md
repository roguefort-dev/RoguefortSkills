# Division in every stage of a transform

Problem: A Fourier transform on the device scales its result by one over its length, and every stage divides by its radix.

Search words: fft normalization, reciprocal, radix 3

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each stage divides by the radix, which stands as a number in the kernel
- **B**: each stage divides by the radix, which arrives as an argument
- **C** `liquiddsp-036`: each stage multiplies by the reciprocal of the radix
- **D** `ppsspp-005`: one multiplication by the reciprocal of the length, before the first stage
- **E** `ppsspp-005`: one multiplication by the reciprocal of the length, after the last stage

## Go straight to

- use: many transforms in registers between load and store: **A**. Gain over B 1.07x, C 1.00x, D 0.92x, E 0.91x.
- use: one transform between load and store: **A**. Gain over C 1.03x, E 1.19x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Not exactly the same result: within rounding.
