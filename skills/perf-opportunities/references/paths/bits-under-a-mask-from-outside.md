# Bits under a mask from outside

Problem: Pack together the bits of a word that a mask selects, with another mask for each word.

Search words: pext, bit extract, compress, bmi2

## Versions

- **A**: a loop over all bits with a branch on each bit of the mask
- **B**: the same loop without a branch: the place moves on by the bit of the mask
- **C** `dolphin-173`: a loop over the ones of the mask only
- **D**: a loop over the runs of ones in the mask, each moved in one piece
- **E**: five bits at a time by a table of 1 KB, until the mask is empty
- **F**: five bits at a time by a table of 1 KB, always six steps
- **G**: eight bits at a time by a table of 64 KB, always four steps
- **H** `ispc-072`: five rounds of mask and shift, worked out from each mask
- **I** `ppsspp-186`: the instruction that extracts the bits under a mask. Needs BMI2.

## Go straight to

- size: any: **I** (`ppsspp-186`). Gain over A 78-320x, B 4.9-30x, C 4.0-67x, D 3.7-76x, E 15-31x, F 14-19x, G 7.3-11x, H 3.1-9.0x.
  - On a processor without BMI2: **H** (`ispc-072`). Gain over A 9.0-96x, B 1.55-3.4x, C 0.57-15x, D 0.56-19x, E 3.2-7.1x, F 2.1-4.4x, G 1.27-2.4x. Slower than C in "mask with 2 random bits" (compiled for plain x86-64), D in "mask with one run of bits" (compiled for plain x86-64).

## Notes

- See the path `bits-under-a-fixed-mask` if the mask is known when the program is compiled.
- See the path `reach-along-the-lines-of-a-board` if the gathered bits are the place in a table of answers.
- See the path `bits-in-another-fixed-order` if the plan is known when the program is written and the bits may change their order.
- The extract instruction is very slow on AMD processors before Zen 3: take H there.
- If word or mask is secret, only B, H and I are candidates: the others branch on the mask or read a table at a place that depends on it. On old AMD processors the time of I depends on the mask, too.
- F as measured takes words of 30 bits: a word of 32 bits needs one step more.
