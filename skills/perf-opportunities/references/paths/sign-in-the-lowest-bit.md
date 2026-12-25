# Sign in the lowest bit

Problem: Unfold whole numbers whose sign was stored in the lowest bit.

Search words: zigzag, decode

## Versions

- **A**: shift right by one, then a branch on the lowest bit that changes the sign
- **B** `duckstation-301`: the same as a choice between two values, without a branch
- **C** `sqlite-110`: shift right by one, XOR with 0 or all ones made from the lowest bit

## Go straight to

- size: any: **C** (`sqlite-110`). Gain over A 1.04-83x, B 1.00x.

## Notes

- See the path `middle-and-side-back-to-two-channels` if a mean and a difference are turned back into two channels.
- Shift an unsigned number, so that no sign bit moves in from the left.
- With random signs the branch guesses wrong for half of the numbers. If nearly all numbers are zero or have the same sign, and each step needs the last result, the versions are nearly equal.
