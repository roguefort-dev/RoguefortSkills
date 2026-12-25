# Decimal floats in few bits

Problem: Keep a column of 64-bit floats that were decimal numbers (prices, readings) in blocks, so that every value comes back bit for bit.

Search words: alp, gorilla, xor compression, lossless, floating point

## Versions

- **A**: raw 64-bit values
- **B** `duckdb-077`: each value XOR the one before; only the bits that differ are stored, with their place and length
- **C** `duckdb-077` + `duckdb-068`: one power of ten for each block, found on a sample, turns the values into whole numbers in few bits; the reader divides; values that do not come back exactly are stored apart
- **D** `duckdb-077` + `duckdb-068`: two powers of ten for each block; the reader multiplies twice

## Go straight to

- use: size counts; shape: numbers with a few decimal places, at most a few percent others (fewest bytes): **C** (`duckdb-077` + `duckdb-068`). Gain over A 2.3-6.5x, B 2.4-5.6x, D 1.01x.
- use: size counts; shape: numbers with all digits in use, such as a sine (fewest bytes): **A**. Gain over B 0.99x, C 1.00x, D 1.00x.
- use: only the speed of reading counts: **A**. Gain over B 8.7-33x, C 4.0-16x, D 3.5-16x. A packed form is read several times slower, unless the raw values have to come from disk or a network.
- use: speed of writing a packed form counts:
  - Compiled for plain x86-64: **B** (`duckdb-077`). Gain over C 1.34-1.37x, D 4.3-4.5x.
  - Compiled with AVX-512 allowed: **C** (`duckdb-077` + `duckdb-068`). Gain over B 1.37-1.55x, D 1.65-1.83x.
- Anything else: **C** (`duckdb-077` + `duckdb-068`), the best over all measured cases without special needs. Gain over A 0.06-0.25x. Slower than A in "8 vectors, readings, 0 to 3 places, decode" (compiled with AVX-512).

## Notes

- See the path `scale-of-decimal-floats` to choose the powers of ten for each block.
- See the path `decimal-floats-to-scaled-integers` if the form is settled (a power of ten and exceptions) and only the loop that makes the whole numbers is slow.
- C and D store a block raw if packing does not make it smaller; such a block is read as fast as in A.
- B can grow above the raw size, by up to 14 bits for each value: store the block raw then.
- Compare bits and not values when you test whether a number comes back: -0 and NaN must go to the values stored apart.
