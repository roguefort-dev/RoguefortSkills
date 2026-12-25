# All subsets of a mask in a list

Problem: Write down all subsets of the set bits of a 64-bit mask, in rising order.

Search words: enumerate, submask, bit trick

## Versions

- **A**: for each number from 0 up, its bits are put one by one into the places of the mask
- **B** `stockfish-129`: the next subset is (s - mask) & mask, until it is 0 again
- **C** `faiss-037`: the list is doubled for each bit of the mask: the new half is the old half with the bit set
- **D**: the bit deposit instruction puts each number into the places of the mask. Needs BMI2.

## Go straight to

- size: masks of about 6 bits: **D**. Gain over A 12x, B 1.58-2.0x, C 1.23-1.42x.
  - On a processor without BMI2: **C** (`faiss-037`). Gain over A 8.2-9.7x, B 1.29-1.43x.
- size: masks of 10 to 14 bits: **C** (`faiss-037`). Gain over A 31-49x, B 2.6-3.1x, D 1.29-1.48x.
- Anything else: **C** (`faiss-037`), the best over all measured cases without special needs. Gain over A 8.2-49x.

## Notes

- See the path `all-subsets-of-a-mask-visited` if the subsets are used at once and not kept.
- On AMD processors before Zen 3 the bit deposit instruction is slow.
