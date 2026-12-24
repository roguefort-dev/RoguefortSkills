# Product of many factors

Problem: The product of many positive numbers that leaves the number range on the way.

## Versions

- **A**: a sum of logarithms
- **B** `sleef-027`: mantissas multiplied, the exponents added in a whole number
- **C** `sleef-027`: the same with 16 products side by side
- **D** `sleef-027`: the same in 4 vector lanes
- **E** `astcenc-050`: a logarithm for the product of every 8 factors
- **F** `eigen-062`: the size looked at after every 16 factors
- **G** `eigen-062`: the same in 4 vector lanes

## Go straight to

- sizes known to be moderate (such as chances from 1e-6 to 1): **G** (`eigen-062`). Faster than A 8.1-53x, B 1.47-10x, C 1.61-7.8x, D 1.08-1.49x, E 1.8-10x, F 1.47-13x.
- sizes of any kind: **D** (`sleef-027`). Faster than A 5.3-48x, B 0.99-9.5x, C 1.24-6.7x.

## Notes

- B, C, D, F and G are also thousands of times more exact than the sum of logarithms.
- For the cost in bits of a few symbols see the path `cost-in-bits-of-several-symbols`.
- If the logarithm is wanted: logarithm of the mantissa product plus exponent times ln 2, one logarithm in all.
