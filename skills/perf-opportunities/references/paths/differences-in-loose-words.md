# Differences in loose words

Problem: Subtract numbers modulo 2^255 - 19 between products (formulas for points of a curve).

Search words: reduction, normalize, lazy reduction, field arithmetic

## Versions

- **A**: five pieces of 51 bits; the second number is settled with carries before each subtraction, so that no piece becomes negative
- **B**: a multiple of the prime is added, then the difference is settled with carries
- **C** `boringssl-054`: a multiple of the prime is added and nothing is carried; the next product takes the larger pieces
- **D** `boringssl-040`: four full words; the borrow at the end is taken back as a constant under a mask, products in full words. Not if the numbers must stay in pieces of 51 bits.

## Go straight to

- size: any: **C** (`boringssl-054`). Gain over A 1.08-1.10x, B 1.08-1.09x, D 0.91-0.92x.

## Notes

- See the path `chain-of-loose-differences` if many differences follow each other without a product.
- See the path `sum-of-loose-differences` if many differences are added up before one product.
- See the path `products-and-sums-for-curve25519` if the form of the numbers is open.
- B and C need a second number that is settled, such as the result of a product; otherwise a piece can fall below zero.
- Not exactly the same result: within the form of a number between the steps: the settled result is the same.
