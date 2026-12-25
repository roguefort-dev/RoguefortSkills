# Numbers brought near one

Problem: Scale a list of positive floats so that its largest item is near 1.

Search words: normalize, exponent, peak

## Versions

- **A**: each item is divided by the largest
- **B**: the reciprocal of the largest, then a multiplication for each item
- **C** `eigen-063`: the bits of the exponent of the largest give a power of two; each item is multiplied by its reciprocal

## Go straight to

- size: about 16 items: **B**. Gain over A 0.90-1.53x, C 0.99-1.08x.
- size: thousands of items: **C** (`eigen-063`). Gain over A 1.85-2.9x, B 0.99-1.14x.
- Anything else: **C** (`eigen-063`), the best over all measured cases without special needs. Gain over A 0.90-2.9x.

## Notes

- See the path `divide-floats-by-one-number` if the divisor is any number and the quotient itself is needed.
- C loses no digit, so scaling back gives the same numbers again, except for items so small that the result is no longer a normal number. A and B round.
- The largest item must be a normal number: zero, infinity and very small numbers need a test first.
- Not exactly the same result: within a factor of two: C divides by the power of two at or below the largest item, so the largest becomes 1 to 2.
