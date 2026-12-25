# Angle of two floats

Problem: The angle of many vectors of two floats (atan2).

Search words: arctan, phase

## Versions

- **A**: atan2 of the library
- **B** `highway-051`: the smaller part is divided by the larger one, atan of the library, then the octant is put right
- **C** `astcenc-045`: a short quotient of the ordered parts, one vector at a time. Not if an error of 0.005 radian is too large. Not exact.
- **D** `astcenc-045`: the same in a loop without branches that the compiler can vectorize. Not if an error of 0.005 radian is too large. Not exact.
- **E** `astcenc-045`: the same with 8 lanes written by hand. Not if an error of 0.005 radian is too large. Not exact. Needs AVX2.
- **F** `volk-050`: ordered parts and an odd polynomial, 8 lanes written by hand. Needs AVX2. Not exact.
- **G** `libvips-036`: both parts cut to four bits, then a table of 256 angles. Not if an error of 0.08 radian is too large. Not if an error of 0.005 radian is too large. Not exact.
- **H** `ffmpeg-069`: ordered parts, one division, then a table of 257 angles. Not exact.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **E** (`astcenc-045`). Gain over A 22-84x, B 12-67x, C 6.8-14x, D 2.1-3.1x, F 1.42-1.53x, G 5.3-10x, H 4.5-9.3x.
    - If an error of 0.005 radian is too large: **F** (`volk-050`). Gain over A 16-55x, B 8.2-44x, H 3.1-6.1x.
      - On a processor without AVX2: **H** (`ffmpeg-069`). Gain over A 4.9-9.1x, B 2.6-7.2x.
        - If the result must be exact: **B** (`highway-051`). Gain over A 0.78-2.9x. Slower than A in "few directions, 4096 vectors: ns per vector" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D** (`astcenc-045`). Gain over A 32-94x, B 13-69x, C 8.0-13x, E 1.05-1.28x, F 1.49-1.56x, G 7.2-11x, H 5.6-8.2x.
    - If an error of 0.005 radian is too large: **F** (`volk-050`). Gain over A 21-62x, B 8.6-46x, H 3.6-5.4x.

## Notes

- See the path `direction-of-gradient-vectors` if x and y are whole numbers and 256 steps are enough.
- See the path `small-angle-between-two-signals` if the angle is a small error between a sample and its reference.
- See the path `sector-of-a-gradient` if only one of four directions is wanted.
- For the vector (0, 0) the library gives 0, but B to F give NaN and G some angle: test for it if it can occur.
- Not exactly the same result: within the error of each formula: C, D and E are off by up to 0.005 radian, H by up to 0.002, F by about 0.000002, G by up to 0.08.
