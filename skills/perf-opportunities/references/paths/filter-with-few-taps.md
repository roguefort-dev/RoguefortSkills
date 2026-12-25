# Filter with few taps

Problem: Filter the rows of small blocks with eight weights, of which the outer ones are often zero.

Search words: fir, pmaddubsw, subpixel, motion compensation, interpolation

## Versions

- **A**: a plain loop over all eight weights for each sample
- **B**: the products are added in 32-bit lanes, always all eight weights. Needs AVX2.
- **C** `dav1d-024`: the same, but the zeros at both ends pick one of four loops with 2, 4, 6 or 8 weights. Needs AVX2.
- **D** `ffmpeg-149`: 16-bit lanes with one instruction that multiplies bytes and adds pairs; always all eight weights. Needs AVX2. Not if the products of some filter do not fit into 16 bits.
- **E** `dav1d-024` + `ffmpeg-149`: 16-bit lanes, and one of four loops by the number of weights. Needs AVX2. Not if the products of some filter do not fit into 16 bits.
- **F** `dav1d-024` + `ffmpeg-149`: 16-bit lanes and one loop whose number of rounds is a variable. Needs AVX2. Not if the products of some filter do not fit into 16 bits.
- **G** `libvips-060` + `dav1d-024` + `ffmpeg-149`: a test for each block whether the sums fit into 16 bits; then as in E, else as in C. Needs AVX2.
- **H** `ffmpeg-160`: one instruction multiplies four bytes and adds them into 32-bit lanes; always all eight weights. Needs AVX-512. Not if the processor has AVX-512 without its instructions for byte products (VNNI).

## Go straight to

- size: blocks 8 or 16 samples wide: **H** (`ffmpeg-160`). Gain over A 11-28x, B 1.94-2.2x, C 0.98-2.2x, D 1.59-1.87x, E 0.87-1.87x, F 1.19-2.3x, G 0.91-1.93x. Slower than E in "16 x 16, 2 weights: ns per sample" (compiled with AVX-512).
  - On a processor without AVX-512: **G** (`libvips-060` + `dav1d-024` + `ffmpeg-149`). Gain over A 10-22x, B 1.14-2.2x, C 0.84-1.21x, D 0.94-1.84x, E 0.88-1.00x, F 1.10-1.28x. Slower than C in "8 x 8, 2 weights: ns per sample" (compiled for plain x86-64), E in "8 x 8, 2 weights: ns per sample" (compiled for plain x86-64).
    - On a processor without AVX2: **A**.
- size: blocks 64 samples wide: **G** (`libvips-060` + `dav1d-024` + `ffmpeg-149`). Gain over A 12-45x, B 2.3-6.2x, C 2.3-2.9x, D 0.97-2.6x, E 0.97-1.02x, F 1.19-1.25x, H 1.09-2.9x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `guesses-at-whole-offsets` if many offsets are whole numbers, where no filter is needed.
- All weights were even and had the sum 128; they were halved, with one bit less in the final shift, which gives the same rounding. Odd weights cannot be halved.
- H reads one sample behind the last one that it needs.
- The versions with lanes work on 8 samples or more at a time: other widths need code for the rest of the row.
- In a build for plain x86-64 the limit to 0..255 in A can become a branch: then A is slower on a noisy picture, as measured here, than on a smooth one.
