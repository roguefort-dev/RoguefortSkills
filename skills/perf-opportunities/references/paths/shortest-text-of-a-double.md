# Shortest text of a double

Problem: Write a double as the shortest text that reads back as the same number.

## Versions

- **A**: the number is written with one digit more each time, and read back, until the result is equal
- **B** `simdjson-094`: one algorithm for the shortest digits (such as Ryu, Grisu or the one in the standard library)

## Go straight to

- size: any: **B** (`simdjson-094`). Gain over A 14x.

## Notes

- See the path `digits-of-a-16-digit-number` if the digits are known as a whole number and only have to be written.
- "Not a number" never reads back as equal. A must stop there on its own.
- Next to a power of two the gap to the smaller neighbour is only half as wide. There A can need one digit more than B.
