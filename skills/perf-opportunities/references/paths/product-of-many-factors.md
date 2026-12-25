# Product of many factors

Problem: The product of many positive numbers that leaves the number range on the way.

Search words: determinant, frexp, logarithm, mantissa

## Versions

- **A**: a sum of logarithms
- **B** `sleef-027`: mantissas multiplied, the exponents added in a whole number
- **C** `sleef-027`: the same with 16 products side by side
- **D** `sleef-027`: the same in 4 vector lanes. Needs AVX2.
- **E** `astcenc-050`: a logarithm for the product of every 8 factors (moderate sizes only)
- **F** `eigen-062`: the size looked at after every 16 factors (moderate sizes only)
- **G** `eigen-062`: the same in 4 vector lanes (moderate sizes only). Needs AVX2.

## Go straight to

- use: factors known to be of moderate size (such as chances from 1e-6 to 1): **G** (`eigen-062`). Gain over A 8.1-50x, B 1.48-10x, C 1.60-4.7x, D 1.08-1.50x, E 1.81-10x, F 1.47-12x.
  - On a processor without AVX2: **C** (`sleef-027`). Gain over A 3.3-10x, B 0.60-2.1x, E 0.73-2.2x, F 0.61-2.6x. Slower than B in "100 factors, shares from 1e-6 to 1: ns per factor" (compiled for plain x86-64), E in "100 factors, shares from 1e-6 to 1: ns per factor" (compiled for plain x86-64), F in "100 factors, shares from 1e-6 to 1: ns per factor" (compiled for plain x86-64).
- use: factors of any size: **D** (`sleef-027`). Gain over A 5.3-46x, B 0.98-9.1x, C 1.24-3.9x.
  - On a processor without AVX2: **C** (`sleef-027`). Gain over A 3.2-10x, B 0.60-2.2x. Slower than B in "100 factors, sizes from 1e-290 to 1e290: ns per factor" (compiled for plain x86-64).
- Anything else: **C** (`sleef-027`), the best over all measured cases without special needs. Gain over A 3.2-30x.

## Notes

- See the path `cost-in-bits-of-several-symbols` for the cost in bits of a few symbols.
- See the path `product-of-many-numbers` if the factors are whole numbers and every digit counts.
- B, C, D, F and G are also far more exact than A and E.
- If the logarithm is wanted: logarithm of the mantissa product plus exponent times ln 2, one logarithm in all.
- All versions but A and E take the bits of the numbers apart: zero, negative and subnormal numbers, infinity and NaN give a wrong result, so test for them.
- E holds only while each product of 8 factors stays in the number range.
- Not exactly the same result: within rounding: less than 1e-13 of the logarithm.
