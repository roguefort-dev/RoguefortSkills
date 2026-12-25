# Short lists over sixteen values

Problem: For many short lists of indexes into the same 16 values, add up the squares of the values that each list names.

Search words: permute, sum of squares, bc7

## Versions

- **A**: one list after the other, one value at a time
- **B**: one list in 8 lanes: the 16 values stay in two registers and are picked by a permutation; a mask cuts off the end. Needs AVX2. Not if the bytes behind the end of a list cannot be read.
- **C** `ppsspp-240`: the same, but two lists share a register, 4 lanes for each. Needs AVX2. Not if the bytes behind the end of a list cannot be read.
- **D** `ppsspp-240`: the same, with the lists taken in order of their length. Needs AVX2. Not if the bytes behind the end of a list cannot be read.
- **E**: one list in 16 lanes: one permutation, one mask. Needs AVX-512. Not if the bytes behind the end of a list cannot be read.
- **F** `ppsspp-240`: four lists share a register, 4 lanes for each. Needs AVX-512. Not if the bytes behind the end of a list cannot be read.
- **G** `ppsspp-240`: the same, with the lists taken in order of their length. Needs AVX-512. Not if the bytes behind the end of a list cannot be read.

## Go straight to

- size: 2 to 6 values in a list: **E**. Gain over A 5.0-5.1x, B 1.05-1.17x, C 1.27-1.53x, D 1.98-2.0x, F 0.93-1.39x, G 1.78-1.97x.
  - On a processor without AVX-512: **B**. Gain over A 4.8x, C 1.21x, D 1.92x.
    - On a processor without AVX2: **A**.
- size: 2 to 14 values in a list: **E**. Gain over A 6.1-7.5x, B 3.0-3.2x, C 2.4-2.7x, D 2.3x, F 1.13-1.93x, G 1.98-2.4x.
  - On a processor without AVX-512: **D** (`ppsspp-240`). Gain over A 3.2x, B 1.27x, C 1.02x.
    - On a processor without AVX2: **A**.
- shape: lists have either 1 or 15 values: **E**. Gain over A 4.0-4.1x, B 2.8-3.3x, C 1.65-1.78x, D 2.2-2.3x, F 1.17-1.88x, G 1.90-2.3x.
  - On a processor without AVX-512: **C** (`ppsspp-240`). Gain over A 2.3x, B 1.60x, D 1.31x.
    - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `scores-of-many-short-lists` if the values do not fit into one or two registers.
- E as written takes at most 16 indexes for each list. A longer list needs a loop.
- All but A read whole registers of indexes, also behind the end of a list. The values that belong to them are cleared by the mask.
- The table held the lists in order of their length already, so a set of bits was enough to put them in order. Any other table needs a sort.
- Not exactly the same result: within rounding: the additions run in another order, so only sums of whole numbers are equal to the last bit.
