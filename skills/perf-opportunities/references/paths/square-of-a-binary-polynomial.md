# Square of a binary polynomial

Problem: Square a polynomial of 128 bits over 0 and 1 (addition is XOR), modulo x^128 + x^7 + x^2 + x + 1.

Search words: ghash, carry-less, pclmul, galois field, reduction

## Versions

- **A**: a general product: three products without carries, one of them for both cross terms. Not if the processor has no instruction for products without carries (PCLMULQDQ).
- **B**: a general product with four products without carries. Not if the processor has no instruction for products without carries (PCLMULQDQ).
- **C**: only the two products of each half with itself; the cross terms cancel each other. Not if the processor has no instruction for products without carries (PCLMULQDQ).
- **D** `highway-024`: the bits are spread with a table of 16 entries in a register, one look-up for each half of a byte. Not if the processor has no instruction for products without carries (PCLMULQDQ). Not if the processor has no byte shuffle (SSSE3).
- **E**: the bits are spread with shifts and masks in 64-bit words
- **F** `ffmpeg-069`: the bits are spread with a table of 256 entries in memory, byte by byte. Its time depends on the input: not for secrets.

## Go straight to

- use: each square is the input of the next: **A**. Gain over B 0.93-0.97x, C 0.91-0.95x, D 0.92-0.93x, E 1.98-1.99x, F 1.39-1.87x.
  - If the processor has no instruction for products without carries (PCLMULQDQ): **F** (`ffmpeg-069`). Gain over E 1.07-1.42x.
    - If the input is secret: **E**.
- use: many squares that do not depend on each other: **D** (`highway-024`). Gain over A 1.66-1.84x, B 1.66-1.84x, C 1.33-1.47x, E 0.92-2.6x, F 3.7-4.0x.
  - If the processor has no instruction for products without carries (PCLMULQDQ): **E**. Gain over F 1.44-4.3x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.50-1.98x. Slower than A in "chain of 126 squares" (compiled with AVX-512).

## Notes

- See the path `check-sum-over-binary-polynomials` if the factors differ, as in a check sum with a key.
- F shows the value through the places it reads. Do not use it for keys or secrets.
- The byte order of the value must be the one of the reduction. Some formats turn the bits around.
- A to D bring the 256 bits of the square back to 128 with two more products without carries. E and F do this with shifts, so only they run without that instruction.
