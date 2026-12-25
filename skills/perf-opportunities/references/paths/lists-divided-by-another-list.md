# Lists divided by another list

Problem: Divide three lists of floats, item by item, by a fourth list.

Search words: reciprocal, perspective divide

## Versions

- **A**: three divisions for each place
- **B** `pcsx2-101`: one reciprocal for each place, then three multiplications. Not if a divisor can be so small or so large that its reciprocal is not a normal number.

## Go straight to

- size: up to thousands of places: **B** (`pcsx2-101`). Gain over A 1.86-2.9x.
  - If a divisor can be so small or so large that its reciprocal is not a normal number: **A**.
- size: lists larger than the cache: **B** (`pcsx2-101`). Gain over A 1.04-1.58x.
  - If a divisor can be so small or so large that its reciprocal is not a normal number: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `divide-floats-by-one-number` if there is a single divisor.
- With a reciprocal a quotient that should be a whole number can come out just below it: do not cut it to an integer afterwards.
- Not exactly the same result: within the last digit.
