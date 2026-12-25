# Zeros at the end of a number

Problem: Take the zeros at the end of a whole number off and count them.

Search words: trailing zeros, modular inverse, divisible, rotate, shortest

## Versions

- **A**: a loop: remainder by 10, and if it is zero the quotient by 10
- **B** `fmt-054`: a product with the inverse of 25 and a turn by two bits give the quotient by 100, or a number above a limit if there is a remainder; one step for a single zero at the end
- **C** `fmt-054`: a first step by 100,000,000 of the same kind, then steps by 100
- **D** `mimalloc-029`: one product with a reciprocal tells whether 10 divides the number; the division comes only then (32-bit numbers)

## Go straight to

- size: 64-bit numbers; rate: none ends in a zero: **A**. Gain over B 1.76-2.7x, C 2.8-3.8x.
- size: 32-bit numbers; rate: none ends in a zero: **D** (`mimalloc-029`). Gain over A 1.16-1.51x, B 2.2-3.2x.
- rate: most numbers end in a few zeros: **B** (`fmt-054`). Gain over A 1.46-1.73x, C 1.11-1.32x, D 1.45-1.60x.
- size: 64-bit numbers; rate: nearly all end in eight zeros or more: **C** (`fmt-054`). Gain over A 3.0-3.3x, B 1.28-1.32x.
- size: 64-bit numbers; rate: about one number in ten ends in a zero, as in numbers at random:
  - Compiled for plain x86-64: **A**. Gain over B 0.94-1.04x, C 1.25-1.39x.
  - Compiled with AVX-512 allowed: **B** (`fmt-054`). Gain over A 1.09-1.14x, C 1.55-1.66x.
- size: 32-bit numbers; rate: about one number in ten ends in a zero, as in numbers at random: **B** (`fmt-054`). Gain over A 1.10-1.21x, D 1.00-1.12x.
- Anything else: **B** (`fmt-054`), the best over all measured cases without special needs. Gain over A 0.37-2.5x. Slower than A in "64-bit numbers, 4096, no zeros" (compiled for plain x86-64).

## Notes

- See the path `zeros-behind-the-last-digit-of-a-text` if the digits are written as text anyway.
- See the path `quotient-by-ten-and-is-it-exact` if one digit is taken off a small number.
- See the path `small-factors-of-a-long-number` if other small factors are looked for.
- Zero never ends the loop in any version: treat it before.
- The inverse belongs to the width of the number: one for 32 bits gives wrong answers with 64.
