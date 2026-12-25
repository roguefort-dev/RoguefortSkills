# First place of a byte without a mask instruction

Problem: Find the first place of a byte with vectors, on a processor that has no instruction to collect one bit from each lane.

Search words: movemask, neon, shift narrow, trailing zeros

## Versions

- **A**: a loop over the bytes
- **B** `volk-017`: code written for another processor is translated: the mask is built from other instructions for each block
- **C** `volk-017`: written for this processor: a cheap test tells whether a block has a hit, and the mask is built once, for that block
- **D**: the mask instruction. Not if the processor cannot collect the top bits of all lanes with one instruction.

## Go straight to

- size: any; hits: the byte stands at the end of the block: **D**. Gain over A 6.5-20x, B 1.24-1.81x, C 1.05-1.57x.
  - If the processor cannot collect the top bits of all lanes with one instruction: **C** (`volk-017`). Gain over A 4.2-16x, B 0.79-1.57x. Slower than B in "place of a byte in 16, at the end" (compiled for plain x86-64).

## Notes

- See the path `one-algorithm-on-several-lane-types` if only yes or no is asked.
- See the path `smallest-signed-byte-without-its-instruction` if another instruction is missing.
- See the path `position-of-a-byte-in-sixteen` if the processor can collect one bit from each lane.
- See the path `lanes-to-a-number` if all hits are walked over or counted, or the compare result is there already.
- Measured on x86-64, where the mask instruction exists; B and C do without it.
- B to D look at whole blocks of 16 bytes. Search a shorter rest with A.
