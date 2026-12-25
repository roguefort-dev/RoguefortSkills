# Nth set bit of a word

Problem: Find the place of the n-th set bit in a 64-bit word, for many words.

Search words: select, pdep, rank, popcount, succinct

## Versions

- **A**: the lowest set bit is cleared n times, then the trailing zeros are counted
- **B** `pcsx2-070`: the processor is asked once at run time; a function pointer leads to a loop over all words that uses the bit deposit instruction. Needs BMI2.
- **C** `pcsx2-070`: the same, but the function pointer is called for each word. Needs BMI2.
- **D** `ares-065`: the choice is made when the program is compiled, for the processor that the build names. Needs BMI2. Not if the program must also run on processors without BMI2.

## Go straight to

- shape: 2 of 64 bits are set: **B** (`pcsx2-070`). Gain over A 7.4-9.7x, C 3.5-4.3x, D 1.00-7.9x.
  - On a processor without BMI2: **A**.
- shape: about half of the bits are set: **B** (`pcsx2-070`). Gain over A 23-31x, C 3.5-4.1x, D 1.00-23x.
  - On a processor without BMI2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- D is the same as A in a build for all processors.
- The word must have more than n set bits.
- Some older processors have the bit deposit instruction but run it very slowly (AMD before Zen 3).
