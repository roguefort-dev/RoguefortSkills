# Common divisor of long numbers

Problem: The greatest common divisor of two numbers of several machine words.

Search words: gcd, euclid, lehmer, binary gcd, bignum

## Versions

- **A**: Euclid with a long division for each step
- **B**: shift and subtract
- **C** `golang-020`: steps simulated on the leading word, collected in four factors and applied to the long numbers together
- **D** `boringssl-062`: 62 steps simulated on the lowest word, collected in a matrix and applied together

## Go straight to

- size: any: **C** (`golang-020`). Gain over A 5.5-28x, B 1.00-29x, D 0.91-16x.

## Notes

- B and D need both numbers above 0: test that first.
