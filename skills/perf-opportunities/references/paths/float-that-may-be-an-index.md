# Float that may be an index

Problem: Tell whether a 64-bit float is a whole number from 0 to 2^32 - 1, and give it as an index.

Search words: array index, float to int, round trip, smi, conversion

## Versions

- **A**: two compares, a conversion to a whole number and back, one more compare
- **B**: a conversion to 32 bits that saturates and one back, one compare
- **C** `luajit-066`: 2^52 is added; the upper half of the bits must be that of 2^52; the lower half is converted back and compared
- **D** `luajit-066`: the same, but 2^52 is subtracted again and the result compared
- **E** `luajit-066`: 2^52 + 2^51 is added; the lower half of the bits is converted back and compared
- **F** `luajit-065`: the exponent tells which bits stand below the point; they must be zero

## Go straight to

- use: the indexes are only added up, so that the loop can run in lanes:
  - Compiled for plain x86-64: **E** (`luajit-066`). Gain over A 3.4-27x, B 3.4x, C 1.94x, D 1.66x, F 4.9-23x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 5.9-6.0x, C 1.42-1.45x, D 1.13-1.15x, E 1.22-1.26x, F 1.87-1.93x.
- use: the index reads a table: **D** (`luajit-066`). Gain over A 1.08-4.4x, B 0.95-1.38x, C 1.00-1.28x, E 0.93-1.20x, F 1.09-4.1x.
- Anything else: **E** (`luajit-066`), the best over all measured cases without special needs. Gain over A 0.80-27x. Slower than A in "all are indexes, alone" (compiled with AVX-512).

## Notes

- The additions need the usual rounding to nearest, and a compiler that does not reorder floats.
- Minus zero counts as index 0 in all versions.
