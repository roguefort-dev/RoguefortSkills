# Quotients rounded down

Problem: Divide many signed 32-bit numbers by the same number and round toward minus infinity.

Search words: floor division, magic number, multiply-high, reciprocal

## Versions

- **A**: a division, and a second one for the remainder, which tells whether to subtract one
- **B**: quotient and remainder of the same two operands stand side by side, which the compiler joins into one division
- **C** `wgn-007`: a division; the quotient times the divisor is compared with the number, no remainder is asked for
- **D** `mimalloc-028` + `jpegturbo-041`: a factor and a shift are prepared once for the divisor; the magnitude is multiplied, and the product with the divisor tells the remainder
- **E** `mimalloc-028` + `jpegturbo-041`: the same factor; a negative number is moved by one before, so no remainder is needed
- **F** `liquiddsp-036`: the number times 1 / d in 64-bit floats, then two corrections with the product
- **G**: a division in 64-bit floats, cut to a whole number, minus one if the cut went up

## Go straight to

- size: about 8 numbers for each divisor: **G**. Gain over A 2.3-5.6x, B 2.6-2.9x, C 2.8-3.2x, D 1.72-1.88x, E 1.63-1.72x, F 2.1-2.5x.
- size: 1,000 numbers or more for each divisor:
  - Compiled for plain x86-64: **E** (`mimalloc-028` + `jpegturbo-041`). Gain over A 3.0-6.6x, B 3.2x, C 3.0-3.3x, D 1.18-1.19x, F 3.0-3.1x, G 1.20-1.21x.
  - Compiled with AVX-512 allowed: **D** (`mimalloc-028` + `jpegturbo-041`). Gain over A 8.9-22x, B 8.9-9.8x, C 9.2-10x, E 1.75-1.87x, F 2.0-2.1x, G 1.79-1.91x.
- Anything else: **D** (`mimalloc-028` + `jpegturbo-041`), the best over all measured cases without special needs. Gain over A 1.22-22x.

## Notes

- See the path `divide-by-one-run-time-number` if the numbers have no sign.
- See the path `quotients-of-64-bit-numbers` if the numbers have 64 bits and no sign.
- See the path `quotients-of-numbers-in-their-full-range` if the numbers have no sign.
- A divisor of zero, and the smallest number divided by -1, need a test before.
- The time of D and E holds the preparation once for each list. If each few numbers have a new divisor, take G.
- The factor needs 33 bits, so the shift is done in two parts. Test it for divisors 1 and -1 and for powers of two.
- The two divisions of A were kept apart on purpose. Compilers usually join them, and A is then the same as B.
