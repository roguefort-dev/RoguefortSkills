# Cosine above a limit

Problem: Test for pairs of vectors whether the product of the normalised first one with the second is above a limit greater than zero.

Search words: dot product, normalize, square root, cone, squared

## Versions

- **A**: the first vector is normalised, then the product is compared with the limit
- **B** `filament-030`: the product is above zero, and its square is above the squared limit times the squared length

## Go straight to

- size: any: **B** (`filament-030`). Gain over A 0.94-1.48x.

## Notes

- See the path `side-of-a-plane` if the limit is zero.
- See the path `angle-below-a-limit` if the cosine is known and the limit is an angle.
- Keep the test for a product above zero: the square loses the sign. With a limit below zero the test is another one: above zero, or the square below.
- Not exactly the same result: within rounding for products close to the limit; if squares overflow or vanish (lengths beyond about 1e19 or below 1e-19 with 32-bit floats), both can be wrong in different ways.
