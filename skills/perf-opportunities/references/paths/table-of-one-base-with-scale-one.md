# Table of one base with scale one

Problem: Build a table of sums of one point whose entries all have scale one.

Search words: batch inversion, affine, elliptic curve, inversion, comb

## Versions

- **A** `boringssl-037`: each entry is divided by its scale with an inversion of its own
- **B** `boringssl-037` + `boringssl-009`: all scales are multiplied together and inverted once; three products for each entry give its inverse

## Go straight to

- size: about 32 entries: **B** (`boringssl-037` + `boringssl-009`). Gain over A 3.5-3.7x.

## Notes

- See the path `table-of-multiples-for-one-use` if the point is public and the table serves a few products only.
- See the path `many-multiples-of-one-point` if the question is which table to use.
- A scale of zero would make every entry wrong: keep such entries out of the product.
