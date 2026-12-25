# Floor of each float

Problem: Compute the floor of every 32-bit float of a list.

Search words: rounding, truncate, roundps, float to int, sse

## Versions

- **A**: the floor function of the library
- **B** `skia-073`: converted to a whole number and back; one is subtracted where the result is larger. Not if values can be NaN or lie beyond 32 bits.
- **C** `skia-073`: the same, written with vector instructions for four values. Not if values can be NaN or lie beyond 32 bits.
- **D** `opus-054`: one conversion to the nearest whole number and back for each value, and one is subtracted where that is larger. Not if values can be NaN or lie beyond 32 bits.
- **E** `ffmpeg-136`: the rounding instruction for four values if the processor has it, tested at run time
- **F** `faiss-053`: the fraction is cut off by the conversion to a whole number and back. Not if values can be negative. Not if values can be NaN or lie beyond 32 bits.

## Go straight to

- use: values can be negative:
  - Compiled for plain x86-64: **E** (`ffmpeg-136`). Gain over A 2.9-24x, B 0.88-2.1x, C 0.95-2.1x, D 1.48-13x. Slower than B in "already whole, 8 values, ns per value" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **A**. Gain over B 0.97-1.77x, C 1.26-3.0x, D 1.72-19x, E 1.05-1.43x.
- use: no value is negative:
  - Compiled for plain x86-64: **E** (`ffmpeg-136`). Gain over A 2.8-24x, B 0.96-2.1x, C 1.00-2.1x, D 1.48-13x, F 0.86-1.05x. Slower than F in "not negative, 8 values, ns per value" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **A**. Gain over B 0.98-1.75x, C 1.26-3.0x, D 1.74-18x, E 1.05-1.41x, F 1.00-1.15x.
- Anything else: **E** (`ffmpeg-136`), the best over all measured cases without special needs. Gain over A 0.70-24x. Slower than A in "already whole, 1000 values, ns per value" (compiled with AVX-512).

## Notes

- See the path `nearest-whole-number-of-doubles` if 64-bit floats are rounded to the nearest whole number.
- In a build that allows newer instructions the compiler uses the rounding instruction for the library function as well.
- On processors without that instruction E falls back to C and then has the limit of C.
- Not exactly the same result: within the sign of zero: -0 can become +0.
