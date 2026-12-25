# Largest size without its place

Problem: Find the largest absolute value of a list of 16-bit numbers.

Search words: peak, saturating, reduction

## Versions

- **A**: the size of each number, then the largest of the sizes
- **B** `opus-057`: the largest and the smallest number are kept, and compared at the end

## Go straight to

- size: about 64 numbers:
  - Compiled for plain x86-64: **B** (`opus-057`). Gain over A 2.3x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.52-1.54x.
- size: thousands of numbers or more: **B** (`opus-057`). Gain over A 1.19-4.2x.
- Anything else: **B** (`opus-057`), the best over all measured cases without special needs. Gain over A 0.65-4.2x. Slower than A in "value of the largest size only, ascending, 64" (compiled with AVX-512).

## Notes

- See the path `position-of-largest-value` if the place is needed as well.
- The size of -32,768 does not fit into 16 bits with a sign.
