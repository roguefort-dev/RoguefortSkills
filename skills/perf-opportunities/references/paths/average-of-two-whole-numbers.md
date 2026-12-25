# Average of two whole numbers

Problem: Average two arrays of 32-bit whole numbers without overflow, rounded down.

Search words: xor, midpoint

## Versions

- **A**: one pair at a time, added in 64 bits
- **B**: the numbers are widened to lanes of 64 bits. Needs AVX2.
- **C** `ffmpeg-157`: lanes of 32 bits: (a and b) plus half of (a xor b). Needs AVX2.

## Go straight to

- size: any: **C** (`ffmpeg-157`). Gain over A 4.0-5.5x, B 0.90-1.37x. Slower than B in "1048576 numbers of 32 bits: ns per number" (compiled for plain x86-64).
  - On a processor without AVX2: **A**.

## Notes

- See the path `average-of-two-pictures` if the numbers are bytes.
- The shift must fit the type: with zeros for numbers without a sign, with the sign bit for numbers with one.
- B and C as measured leave out the numbers after the last 8: treat them apart.
