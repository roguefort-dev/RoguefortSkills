# Pixels between four texels

Problem: Mix 16 bytes from four rows with two weights of 0 to 256, first along x, then along y.

Search words: bilinear, lerp, saturating, fixed point, warp

## Versions

- **A**: bytes are widened to 16 bits once and stay so through all three steps; made narrow at the end
- **B**: exact products in 32 bits, rounded once at the end
- **C** `ffmpeg-149`: each of the three steps ends with bytes again, as a plain loop
- **D** `libvips-049`: one product gives four weights that add up to 256; one weighted sum in 16 bits, rounded once
- **E** `ffmpeg-149`: bytes in pairs with the instruction that multiplies two bytes and adds the products; weights of 7 bits. Needs AVX2.

## Go straight to

- use: the time counts: **A**. Gain over B 1.26-2.7x, C 0.94-1.20x, D 1.05-1.51x, E 1.57-1.60x.
- use: the mean error counts (fewest steps): **B**. Gain over A 1.23x, C 1.23x, D 1.02x, E 1.32x.

## Notes

- The instruction of E exists since SSSE3, below AVX2.
- D has nearly the mean error of B, and in the build for plain x86-64 it takes less than half of its time.
- Not exactly the same result: within two steps of a byte.
