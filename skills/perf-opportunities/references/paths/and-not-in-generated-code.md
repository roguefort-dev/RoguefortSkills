# And not in generated code

Problem: Generated code needs the bits of one register that are not set in another one.

Search words: andn, pdep, bmi, bit clear

## Versions

- **A**: mov, not, and
- **B** `dolphin-202`: one andn. Not if a processor without BMI1 must run it.

## Go straight to

- size: any: **B** (`dolphin-202`). Gain over A 1.31-1.32x.
  - If a processor without BMI1 must run it: **A**.
