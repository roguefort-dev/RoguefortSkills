# Small number added to a long one

Problem: Add a small number to a whole number of many 64-bit digits, into a new number.

Search words: bignum, increment, propagate

## Versions

- **A**: a loop over all digits that hands on the carry, into room for one digit more
- **B** `golang-080`: the loop ends as soon as nothing is carried; the other digits are copied as a block. Its time depends on the input: not for secrets.
- **C** `cpython-130`: all digits, but room for a further digit only if the top digit can overflow. Its time depends on the input: not for secrets.
- **D** `golang-080` + `cpython-130`: both: the loop ends early, and room only if it can be needed. Its time depends on the input: not for secrets.

## Go straight to

- size: up to about 16 digits: **A**. Gain over B 0.92-1.10x, C 1.00-1.10x, D 0.96-1.07x.
- size: hundreds of digits or more: **B** (`golang-080`). Gain over A 1.44-4.5x, C 1.47-4.5x, D 1.00-1.09x.
  - If the input is secret: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `two-long-numbers-added` if both numbers are long.
- See the path `negative-of-a-long-number` if the number is negated.
- C and D look at the top digit: a number without any digits needs a branch of its own.
- If the numbers are secret, keep the number of digits fixed: A too leaves out the further digit when it is zero.
