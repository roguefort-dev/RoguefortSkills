# Digits of a 16 digit number

Problem: Write the digits of a whole number with exactly 16 digits, without the zeros at the end.

Search words: itoa, swar, trailing zeros, float formatting

## Versions

- **A**: zeros at the end are removed by division, then one digit at a time, and the digits are turned around
- **B** `simdjson-094`: two halves of 8 digits, each made in one 64-bit word with a few multiplications; the second half is left out if it is zero

## Go straight to

- size: any: **B** (`simdjson-094`). Gain over A 2.8-3.8x.

## Notes

- See the path `shortest-text-of-a-double` if the shortest digits of a double must be found first.
- See the path `point-inside-a-row-of-digits` if a point goes in front of, among or behind the digits.
- The number must not be zero, and it must have 16 digits, or B writes zeros in front.
