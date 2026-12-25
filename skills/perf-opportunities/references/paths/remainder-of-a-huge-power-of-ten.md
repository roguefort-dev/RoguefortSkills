# Remainder of a huge power of ten

Problem: Work out the remainder of a decimal number, digits times a power of ten, by 2^61 - 1.

Search words: modular reduction, mersenne, modular exponentiation

## Versions

- **A**: the long number is built and divided word by word
- **B**: the remainder is multiplied by ten for each step of the exponent
- **C** `cpython-091`: squares and products of remainders by the bits of the exponent, each brought down by a division
- **D** `cpython-091`: the same, each product brought down by a shift and an addition
- **E** `cpython-091` + `cpython-015`: the same with five bits of the exponent at a time and a table of 32 powers
- **F**: for each group of five bits a table holds the finished powers, and only their products are left

## Go straight to

- size: exponents up to 20: **F**. Gain over A 21-22x, B 3.8-4.2x, C 3.1-4.3x, D 2.4-3.5x, E 1.19-1.27x.
- size: exponents up to 300 or 20,000: **F**. Gain over A 37-9221x, B 48-2410x, C 6.5-9.6x, D 5.4-6.6x, E 2.4-4.0x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 21-9221x.

## Notes

- See the path `power-modulo-a-long-number` if the modulus is a long number.
- The shift and addition work for a modulus of the form 2^n - 1 only.
- F needs a table for each five bits: with four of them the exponent must be below 2^20, so test it before. Larger exponents need more tables, or E.
- For negative exponents use the inverse of ten in the same way.
- The digits before the power were one word here, up to 18 of them. Bring longer ones below the modulus first.
