# Signed compared with unsigned

Problem: For pairs of a signed and an unsigned 64-bit number, say whether the signed one is smaller.

Search words: mixed sign, integer compare, sql

## Versions

- **A**: both numbers are converted to 64-bit floats and compared. Not if numbers can lie beyond 2^53.
- **B**: both numbers are converted to 128-bit integers and compared
- **C** `numpy-055`: signed number below zero, "or" (`||`) signed number read as unsigned is smaller: the second question is asked only if it is needed
- **D** `numpy-055`: the same two questions, both always asked and joined with `|`
- **E**: the unsigned number is read as a signed one; true if that is negative, or if the signed number is smaller
- **F** `numpy-055`: blocks of 256: if no signed number of the block is negative, all are compared as unsigned numbers, else as D
- **G** `highway-083` + `numpy-055`: 4 lanes of AVX2: the top bit of both sides is flipped, so that the signed comparison of the processor answers the unsigned question. Needs AVX2. Needs BMI2.

## Go straight to

- size: about 8 pairs in a call: **G** (`highway-083` + `numpy-055`). Gain over A 0.94-2.2x, B 0.94-2.3x, C 1.00-2.2x, D 0.95-2.2x, E 0.94-2.2x, F 1.11-2.5x. Without AVX2, A, B, D and E tie, and the one named below is chance: take E, which is exact and also good for longer lists.
  - On a processor without AVX2: **B**. Gain over A 0.99-1.00x, C 0.99-2.4x, D 1.00-1.01x, E 1.00-1.01x, F 1.10-1.33x.
- size: 1,000 pairs or more in a call:
  - Compiled for plain x86-64: **G** (`highway-083` + `numpy-055`). Gain over A 3.0-3.9x, B 3.1-4.1x, C 2.0-18x, D 2.1-2.9x, E 2.1-2.9x, F 2.0-3.3x.
    - On a processor without AVX2: **E**. Gain over A 1.36-1.42x, B 1.40-1.46x, C 0.95-6.7x, D 0.99-1.04x, F 0.91-1.19x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 1.00-1.05x, B 3.2-4.0x, C 0.99-1.04x, D 0.98-1.02x, F 0.98-1.45x, G 1.12-1.18x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.99-1.42x.

## Notes

- With signs in random order the branch of C is guessed wrong again and again if the loop is compiled for plain x86-64.
- The opposite question, unsigned smaller than signed, needs a form of its own: the signed number is not negative, and the unsigned one is smaller than it read as unsigned.
- G writes four answers as bytes with the bit deposit instruction, which is very slow on AMD processors before Zen 3.
- Not exactly the same result: within what 64-bit floats confuse: A gives wrong answers for numbers beyond 2^53 that lie close together, all other versions are exact.
