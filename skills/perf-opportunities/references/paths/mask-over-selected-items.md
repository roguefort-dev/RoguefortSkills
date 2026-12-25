# Mask over selected items

Problem: Combine two masks, when the second has one bit for each item that passed the first.

Search words: pdep, compose, selection vector, set bits

## Versions

- **A**: two cursors, item by item
- **B**: the positions of the first mask are listed; each set bit of the second picks one from the list
- **C**: word by word: the next bits of the second mask are dealt out to the set bits of the first in a loop; empty and full words are taken apart first
- **D** `polars-117`: word by word: the bits are moved to their places in six rounds of shifts and masks; empty and full words are taken apart first
- **E** `polars-117`: word by word with the bit deposit instruction. Needs BMI2.
- **F** `polars-117`: the same, with a branch for words that are empty or full. Needs BMI2.

## Go straight to

- rate: the first mask passes about 1%:
  - Compiled for plain x86-64: **B**. Gain over A 23-28x, C 1.04-1.48x, D 5.4-8.4x.
  - Compiled with AVX-512 allowed: **F** (`polars-117`). Gain over A 26-29x, B 1.23-1.46x, C 1.36-1.65x, D 8.0-8.9x, E 1.28-1.34x.
    - On a processor without BMI2: **B**. Gain over A 20-21x, C 1.11-1.13x, D 5.5-7.2x.
- rate: the first mask passes half of the items or more, or whole runs:
  - Compiled for plain x86-64: **D** (`polars-117`). Gain over A 3.3-42x, B 2.5-43x, C 1.09-2.5x.
  - Compiled with AVX-512 allowed: **E** (`polars-117`). Gain over A 35-165x, B 27-70x, C 0.91-22x, D 1.09-13x, F 0.80-1.27x. Slower than F in "4,096 items, first mask passes runs" (compiled with AVX-512).
    - On a processor without BMI2: **D** (`polars-117`). Gain over A 3.1-58x, B 2.3-62x, C 0.83-2.6x. Slower than C in "262,144 items, first mask passes 100%" (compiled with AVX-512).
- Anything else: **D** (`polars-117`), the best over all measured cases without special needs. Gain over A 3.0-58x.

## Notes

- Some older AMD processors (before Zen 3) take very long for the deposit instruction.
- Bits of the second mask behind its last item must be zero: in B they lead past the end of the list.
