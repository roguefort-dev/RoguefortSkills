# Four small numbers through the same steps

Problem: Carry the four small entries of a matrix through 30 steps of a common divisor, each of which may exchange, add and double them.

Search words: gcd, modular inverse

## Versions

- **A**: four variables, and masks in the place of branches
- **B** `mimalloc-066`: two entries in one 64-bit variable; every operation of a row is done once for both
- **C**: two entries in the lanes of one 128-bit register
- **D**: four variables; the number of zero bits at the end of the number tells how many steps are only doublings, and these are done with one shift. Its time depends on the input: not for secrets.

## Go straight to

- size: any: **D**. Gain over A 1.79-1.85x, B 1.50-1.54x, C 1.44-1.49x.
  - If the input is secret: **C**. Gain over A 1.20-1.28x, B 1.01-1.07x.

## Notes

- See the path `two-small-results-of-one-loop` if a count and a sum are taken from a list.
- Entries stay between -2^30 and 2^30. In B the lower half has a sign and borrows from the upper one: take the lower half off before the upper one is read.
- A, B and C need the same time for all numbers, as secret ones require.
