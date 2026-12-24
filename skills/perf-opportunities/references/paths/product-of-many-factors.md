# Product of many factors

Problem: The product of many positive numbers that leaves the number range on the way.

## Versions

- **A**: a sum of logarithms
- **B** `sleef-027`: mantissas multiplied, the exponents added in a whole number
- **C** `sleef-027`: the same with 16 products side by side
- **D** `sleef-027`: the same in 4 vector lanes. Needs AVX2.
- **E** `astcenc-050`: a logarithm for the product of every 8 factors (moderate sizes only)
- **F** `eigen-062`: the size looked at after every 16 factors (moderate sizes only)
- **G** `eigen-062`: the same in 4 vector lanes (moderate sizes only). Needs AVX2.

## Go straight to

- use: factors known to be of moderate size (such as chances from 1e-6 to 1): **G** (`eigen-062`). Gain over A 8.1-53x, B 1.47-10x, C 1.61-7.8x, D 1.08-1.49x, E 1.80-10x, F 1.47-13x.
  - On a processor without AVX2: **B** (`sleef-027`). Gain over A 4.7-5.5x, C 0.75-1.96x, E 1.00-1.22x, F 1.02-1.22x. Slower than C in "1048576 factors, shares from 1e-6 to 1: ns per factor" (compiled for plain x86-64).
- use: factors of any size: **D** (`sleef-027`). Gain over A 5.3-48x, B 0.99-9.5x, C 1.24-6.7x.
  - On a processor without AVX2: **B** (`sleef-027`). Gain over A 4.7-5.4x, C 0.78-1.90x. Slower than C in "1048576 factors, sizes from 1e-290 to 1e290: ns per factor" (compiled for plain x86-64).
- Anything else: **C** (`sleef-027`), the best over all measured cases without special needs.

## Notes

- See the path `cost-in-bits-of-several-symbols` for the cost in bits of a few symbols.
- B, C, D, F and G are also far more exact than A and E.
- If the logarithm is wanted: logarithm of the mantissa product plus exponent times ln 2, one logarithm in all.
- All versions but A and E take the bits of the numbers apart: zero, negative and subnormal numbers, infinity and NaN give a wrong result, so test for them.
- E holds only while each product of 8 factors stays in the number range.
- Not exactly the same result: within rounding: less than 1e-13 of the logarithm.
