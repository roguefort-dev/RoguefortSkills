# Ascii lowercase

Problem: Change ASCII letters to lower case, other bytes unchanged.

## Versions

- **A**: a test and a branch for each byte, or a loop the compiler cannot vectorize
- **B**: a range test for each byte in a loop that the compiler vectorizes
- **C**: a table with 256 entries
- **D** `abseil-084`: one signed compare and an XOR for each byte
- **E** `capnp-035`: eight letters in one 64-bit word

## Go straight to

- texts of 20 bytes or more, blocks of text: **D** (`abseil-084`). Faster than A 12-196x, B 0.99-1.45x, C 1.32-14x, E 0.84-7.4x. Slower in some cases than E (most in "length 20..=60", all instructions).
- texts of 4 to 8 bytes, build with AVX2 or better: **E** (`capnp-035`). Faster than A 13-19x, B 2.2-2.7x, C 1.4-1.64x, D 2.1-2.7x.
- texts of a few bytes of any length: **E** (`capnp-035`). Faster than A 4.3-4.4x, B 1.21-1.22x, C 0.95-1.15x, D 1.17-1.2x.
