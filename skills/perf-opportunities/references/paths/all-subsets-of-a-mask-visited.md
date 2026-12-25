# All subsets of a mask visited

Problem: Go through all subsets of the set bits of a 64-bit mask in rising order and use each one once.

Search words: enumerate, submask, bit trick

## Versions

- **A**: for each number from 0 up, its bits are put one by one into the places of the mask
- **B** `stockfish-129`: the next subset is (s - mask) & mask, until it is 0 again
- **C** `faiss-037`: a list of all subsets is made by doubling it for each bit, then read. Takes more memory.
- **D**: the bit deposit instruction puts each number into the places of the mask. Needs BMI2.

## Go straight to

- size: masks of about 14 bits: **C** (`faiss-037`). Gain over A 19-29x, B 1.20-2.3x, D 0.96-1.87x.
  - If memory is tight: **D**. Gain over A 16-19x, B 1.25x.
    - On a processor without BMI2: **B** (`stockfish-129`). Gain over A 13-16x.
- size: masks of about 22 bits: **D**. Gain over A 24-32x, B 1.26-1.48x, C 1.01-1.46x.
  - On a processor without BMI2: **C** (`faiss-037`). Gain over A 22-24x, B 1.02-1.25x.
    - If memory is tight: **B** (`stockfish-129`). Gain over A 19-22x.
- Anything else: **B** (`stockfish-129`), the best over all measured cases without special needs. Gain over A 13-22x.

## Notes

- See the path `all-subsets-of-a-mask-in-a-list` if the list is needed anyway.
- On AMD processors before Zen 3 the bit deposit instruction is slow.
