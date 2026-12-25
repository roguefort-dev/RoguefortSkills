# Each member of a set as a mask

Problem: Go through the members of a 64-bit set and use each one as a mask with a single bit.

Search words: isolate, lowest set bit, blsi, trailing zeros, clear lowest

## Versions

- **A**: the index of the lowest bit is found, a one is shifted to it, and the bit is cleared with that mask
- **B** `blake3-018`: the mask is x AND -x, and the bit is cleared with x AND (x - 1)
- **C** `blake3-018`: the mask is x AND -x, and the bit is cleared by XOR with the mask

## Go straight to

- size: any: **B** (`blake3-018`). Gain over A 0.98-1.29x, C 0.99-1.29x.

## Notes

- See the path `none-one-or-several-members` if only the number of members counts.
- See the path `one-record-for-each-set-bit` if the index of each set bit is wanted.
