# Negative of a long number

Problem: Negate a number of many 64-bit digits in two's complement.

Search words: constant time, bignum, limb

## Versions

- **A**: each digit is inverted and the carry of the added 1 is handed on through all of them
- **B** `golang-080`: zeros at the low end stay, the first other digit is negated, all further ones are only inverted. Its time depends on the input: not for secrets.

## Go straight to

- size: up to about 4 digits: **A**. Gain over B 0.91-1.12x.
- size: 16 digits or more: **B** (`golang-080`). Gain over A 0.95-2.9x.
  - If the input is secret: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `small-number-added-to-a-long-one` if a small number is added.
