# Ascii lowercase

Problem: Change ASCII letters to lower case, other bytes unchanged.

Search words: tolower, case conversion, upper case, swar

## Versions

- **A**: a test and a branch for each byte, or a loop the compiler cannot vectorize
- **B**: a range test for each byte in a loop that the compiler vectorizes
- **C**: a table with 256 entries
- **D** `abseil-084`: one signed compare and an XOR for each byte
- **E** `capnp-035`: eight letters in one 64-bit word

## Go straight to

- size: texts of up to about 60 bytes: **E** (`capnp-035`). Gain over A 4.3-19x, B 0.88-2.7x, C 0.84-1.61x, D 0.80-2.7x. Slower than B in "length 8..=8" (compiled for plain x86-64), C in "length 4..=4" (compiled for plain x86-64), D in "length 8..=8" (compiled for plain x86-64).
- size: blocks of thousands of bytes: **D** (`abseil-084`). Gain over A 155-197x, B 0.99-1.44x, C 11-14x, E 6.0-7.3x.
- Anything else: **D** (`abseil-084`), the best over all measured cases without special needs. Gain over A 3.5-197x.

## Notes

- See the path `text-column-in-one-piece` if many texts are changed, as the texts of a column that lie one after the other in one block.
- See the path `lower-case-header-name` if illegal bytes must be found as well.
- See the path `names-equal-in-any-case` if two names are only compared.
- See the path `names-that-are-mostly-normal` if most texts need no change and can be returned as they are.
