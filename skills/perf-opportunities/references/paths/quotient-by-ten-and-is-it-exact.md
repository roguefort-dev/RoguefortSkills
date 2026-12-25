# Quotient by ten and is it exact

Problem: Divide a small number (below 640) by 10 and tell whether a remainder is left.

Search words: modular inverse, divisibility, multiply-shift, itoa

## Versions

- **A**: n / 10 and n % 10 == 0
- **B** `fmt-055`: one product with 6,554: the quotient stands above bit 16, and bits 8 to 15 are zero only if there is no remainder
- **C** `fmt-054`: n / 10, and a product with the inverse of 5, turned by one bit and compared with a limit

## Go straight to

- size: any: **B** (`fmt-055`). Gain over A 1.13-2.1x, C 1.13-1.79x.

## Notes

- See the path `zeros-at-the-end-of-a-number` if all zeros at the end are taken off a large number.
- The constant of B was tested for every number from 0 to 639. For another range or divisor test all values again.
