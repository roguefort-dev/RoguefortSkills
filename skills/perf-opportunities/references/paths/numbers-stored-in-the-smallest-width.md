# Numbers stored in the smallest width

Problem: Collect whole numbers in a column with 1, 2, 4 or 8 bytes for each, as many as the largest one needs.

Search words: adaptive width, widen, narrow, builder

## Versions

- **A**: the width is tested for each number; if it is too small, all stored ones are widened
- **B** `arrow-053`: 64 numbers are collected at full width, joined with "or", and stored in one loop
- **C** `arrow-053`: the same with 1,024 numbers
- **D**: all numbers are collected at full width; the width is found at the end. Takes more memory.

## Go straight to

- shape: all numbers small, or sizes at random: **B** (`arrow-053`). Gain over A 1.54-7.5x, C 1.07-2.2x, D 1.36-7.9x.
- shape: a large number comes late; size: about 100 numbers: **C** (`arrow-053`). Gain over A 3.1-3.3x, B 2.2-2.3x, D 2.3-2.5x.
- shape: a large number comes late; size: 10,000 numbers or more: **D**. Gain over A 1.91-7.0x, B 1.65-6.3x, C 1.81-6.0x.
  - If memory is tight: **B** (`arrow-053`). Gain over A 1.08-1.18x, C 0.95-1.19x.
- Anything else: **B** (`arrow-053`), the best over all measured cases without special needs. Gain over A 1.08-7.5x.

## Notes

- See the path `column-built-value-by-value` for the bitmap of missing values.
- See the path `utf-8-bytes-to-the-narrowest-text` if letters are decoded from UTF-8.
- The numbers had no sign. With a sign, join x xor (x shifted right by 63) and leave one bit for the sign.
- With B and C the last group must be stored before anybody reads the column.
