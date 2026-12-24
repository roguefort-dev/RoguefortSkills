# Ascii lowercase

Problem: Change ASCII letters to lower case, other bytes unchanged.

## Versions

- **A**: a test and a branch for each byte, or a loop the compiler cannot vectorize
- **B**: a range test for each byte in a loop that the compiler vectorizes
- **C**: a table with 256 entries
- **D** `abseil-084`: one signed compare and an XOR for each byte
- **E** `capnp-035`: eight letters in one 64-bit word

## Go straight to

- size: texts of up to about 60 bytes: **E** (`capnp-035`). Gain over A 4.3-19x, B 0.82-2.7x, C 0.87-1.64x, D 0.76-2.7x. Slower than B in "length 8..=8" (compiled for plain x86-64), C in "length 4..=4" (compiled for plain x86-64), D in "length 8..=8" (compiled for plain x86-64).
- size: blocks of thousands of bytes: **D** (`abseil-084`). Gain over A 157-196x, B 0.99-1.45x, C 12-14x, E 6.3-7.4x.
- Anything else: **D** (`abseil-084`), the best over all measured cases without special needs.

## Notes

- See the path `text-column-in-one-piece` if many texts lie one after the other in one block.
- See the path `lower-case-header-name` if illegal bytes must be found as well.
