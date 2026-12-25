# Product of complex numbers

Problem: Multiply arrays of complex numbers.

Search words: complex multiply, nan, fma, isnan

## Versions

- **A**: each product is tested for "not a number" in both parts and repaired if an infinity was lost
- **B** `volk-016`: only the textbook formula, as with the compiler flag for a limited range. Not if infinite values or products too large for the type can occur and must stay infinite.

## Go straight to

- size: any: **B** (`volk-016`). Gain over A 1.40-1.45x.
  - If infinite values or products too large for the type can occur and must stay infinite: **A**.

## Notes

- See the path `complex-array-multiply` if the code has the textbook formula already, without a test for "not a number".
