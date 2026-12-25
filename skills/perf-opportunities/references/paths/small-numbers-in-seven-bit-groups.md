# Small numbers in seven bit groups

Problem: Write whole numbers of up to 21 bits in groups of seven bits, with a flag in each byte that says whether another one follows.

Search words: varint, leb128, encoder, pdep

## Versions

- **A**: a loop that writes one byte for each group
- **B** `folly-154`: no loop: the groups are moved to their places by shifts, the length comes from the number of bits, four bytes are stored at once
- **C** `folly-154`: the same, with the bit-deposit instruction. Needs BMI2.

## Go straight to

- hits: nearly all numbers fit into one byte: **A**. Gain over B 2.4-3.6x, C 2.5-3.1x.
- hits: a third of the numbers or more need two or three bytes:
  - Compiled for plain x86-64: **C** (`folly-154`). Gain over A 0.94-1.74x, B 1.18-1.19x.
    - On a processor without BMI2: **B** (`folly-154`). Gain over A 0.80-1.47x. Slower than A in "encoding 20,000 numbers, evenly spread" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B** (`folly-154`). Gain over A 1.12-1.80x, C 1.05x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `array-of-small-numbers-from-a-file` if the numbers are read.
- B and C always store four bytes: leave room behind the end of the output.
- The form as measured has a sign: the top bit of the last group is the sign. Without a sign the length is worked out with one bit less.
