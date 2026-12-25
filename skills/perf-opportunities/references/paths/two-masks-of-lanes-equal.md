# Two masks of lanes equal

Problem: Are two vectors of 8 lanes, each lane all ones or zero, the same?

Search words: movemask, ptest, xor

## Versions

- **A**: lane by lane, with an exit at the first difference
- **B**: the sign bits of both vectors are packed into whole numbers, which are compared. Needs AVX2.
- **C**: the lanes are compared, and the answers are packed into one number that must be all ones. Needs AVX2.
- **D** `eigen-061`: both vectors are XORed; one test instruction asks whether any bit is left. Needs AVX2.

## Go straight to

- size: any: **D** (`eigen-061`). Gain over A 2.6-7.6x, B 1.15-1.35x, C 0.99-1.03x.
  - On a processor without AVX2: **A**.

## Notes

- See the path `all-items-of-a-group-equal` if the lanes of one vector are compared with each other.
- B looks at the top bit of each lane only: right for masks, not for other numbers.
