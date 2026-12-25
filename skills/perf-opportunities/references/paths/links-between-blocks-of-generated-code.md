# Links between blocks of generated code

Problem: Generated code consists of small blocks, and a block often leads to the one that stands right behind it.

Search words: fall-through, jump, block linking

## Versions

- **A**: each block ends with a jump, also if it leads to the next instruction
- **B** `dolphin-193`: in that case an operation that does nothing fills the place of the jump
- **C** `dolphin-193`: nothing stands between the two blocks. Not if a link can lead to another block later.

## Go straight to

- size: any: **B** (`dolphin-193`). Gain over A 2.7-2.9x, C 1.00x.

## Notes

- The empty operation must be as long as the jump that may have to be written there later. Two bytes were measured; a jump over a longer distance takes five.
