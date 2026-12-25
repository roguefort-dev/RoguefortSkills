# Remainders of four floats

Problem: Bring groups of four floats into a period whose size is known only at run time, with the sign of the value.

Search words: fmod, wrap, floor, reciprocal

## Versions

- **A**: the remainder of the library for each value
- **B**: the value minus its whole quotient times the size, one value at a time. Not if the result must be the exact remainder, or if quotients can reach two billion.
- **C** `wgn-007`: the same in four lanes, with one division of vectors. Not if the result must be the exact remainder, or if quotients can reach two billion.
- **D** `wgn-007`: the same, the quotient as a product with 1 / size. Not if the result must be the exact remainder, or if quotients can reach two billion.
- **E** `volk-049`: four lanes, and the size is taken off in two parts, the first with few bits. Not if the result must be the exact remainder, or if quotients can reach two billion.
- **F**: the size is subtracted once from the lanes that reach it, chosen by a mask. Not if a value can be two periods away from zero or more.

## Go straight to

- size: quotients below 2: **F**. Gain over A 51-73x, B 7.0-9.2x, C 1.27-1.88x, D 1.44-2.2x, E 1.89-2.8x.
  - If a value can be two periods away from zero or more: **C** (`wgn-007`). Gain over A 39-40x, B 4.9-5.5x, D 1.13-1.15x, E 1.48-1.49x.
    - If the result must be the exact remainder, or if quotients can reach two billion: **A**.
- size: quotients up to 100 or a million: **C** (`wgn-007`). Gain over A 50-53x, B 4.9-5.5x, D 1.13-1.16x, E 1.47-1.50x.
  - If the result must be the exact remainder, or if quotients can reach two billion: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `phase-brought-back-into-its-period` if a phase grows by a step for each sample.
- See the path `value-brought-back-into-a-range` if the range goes from a lower to an upper end, or mostly the value lies inside already.
- B to E give a useless number if the quotient does not fit into 32 bits, and for infinity and "not a number".
- D was as exact as C in these runs. E was no more exact than C at quotients near a million, because the quotient itself is rounded.
- In B to E the quotient can be rounded up when the value is close to a multiple of the size. The result then has the wrong sign or is as large as the size itself: test for it if this does harm.
- Not exactly the same result: within rounding: with quotients up to a hundred the error is a few millionths of the size, with quotients near a million it reaches a twentieth of the size, and about one result in a hundred lands at the other end of the period.
