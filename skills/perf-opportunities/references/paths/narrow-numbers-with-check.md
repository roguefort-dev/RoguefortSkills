# Narrow numbers with check

Problem: Convert a column to a narrower type; a value that does not fit gives 0, and a bit says so.

Search words: cast, null bitmap, saturating

## Versions

- **A**: each value is tested; a branch writes the result and the bit
- **B**: no branch: the value or 0 is chosen, and the bits are gathered in a word
- **C**: two loops: one makes the bits, one the values
- **D** `opus-030`: 1,024 values are tested as a whole; if all fit, a plain loop converts them, else each one is tested
- **E** `opus-030`: the same, but a block with a bad value takes the two loops
- **F** `opus-030`: 64 values are tested as a whole; else the loop without a branch
- **G** `opus-030`: the whole column is converted while the test is collected; if one value was bad, all is done again with the two loops

## Go straight to

- hits: every value fits, or all but one in many thousands: **E** (`opus-030`). Gain over A 2.1-7.9x, B 1.14-1.87x, C 1.37-2.8x, D 0.87-1.18x, F 1.04-1.45x, G 0.85-3.7x. Slower than D in "65,543 numbers from f64 to i32, all fit" (compiled with AVX-512), G in "65,543 numbers from f64 to i32, all fit" (compiled with AVX-512).
- hits: a hundredth of the values or more do not fit: **B**. Gain over A 1.39-28x, C 1.25-1.87x, D 1.80-28x, E 1.19-1.80x, F 0.97-1.63x, G 1.79-2.6x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.33-28x.

## Notes

- Test the value before the conversion, in the wide type. NaN must fail the test: write "in range" and not "not out of range".
- To test the whole column in one pass, count the values that do not fit. With a flag that is only combined with each test, the compiler here made no vector loop for f64.
