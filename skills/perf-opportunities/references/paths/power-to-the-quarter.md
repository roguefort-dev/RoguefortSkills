# Power to the quarter

Problem: Raise every 32-bit float of a list to the power 1/4.

Search words: sqrt, square root, powf, fast math

## Versions

- **A**: the general power function
- **B** `dolphin-048`: the square root of the square root; the compiler makes vectors of the loop
- **C** `dolphin-048`: the same, but the loop stays with one value at a time

## Go straight to

- size: lists of about a thousand numbers: **B** (`dolphin-048`). Gain over A 8.6-18x, C 4.0-8.0x.

## Notes

- See the path `power-with-a-half-exponent` if the power is 1.5.
- See the path `power-curve-on-floats` if the power is any other constant.
- Look into the machine code whether the loop became vectors; that is a large part of the gain.
- Not exactly the same result: within rounding, for numbers that are not negative.
