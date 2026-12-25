# Shortest text of a double

Problem: Write a double as the shortest text that reads back as the same number.

Search words: dtoa, ryu, grisu, float to string, trailing zeros

## Versions

- **A**: the number is written with one digit more each time, and read back, until the result is equal
- **B** `simdjson-094`: one algorithm for the shortest digits (such as Ryu, Grisu or the one in the standard library)

## Go straight to

- size: any: **B** (`simdjson-094`). Gain over A 14x.

## Notes

- See the path `digits-of-a-16-digit-number` if the digits are known as a whole number and only have to be written.
- See the path `shortest-digits-of-a-double` if the digits and the power of ten are wanted as numbers, for a format of its own.
- See the path `doubles-that-are-mostly-whole-as-text` if most numbers are whole, or the same numbers come again and again.
- See the path `double-with-very-many-digits` if a given number of decimals is wanted, however many.
- "Not a number" never reads back as equal. A must stop there on its own.
- Next to a power of two the gap to the smaller neighbour is only half as wide. There A can need one digit more than B.
