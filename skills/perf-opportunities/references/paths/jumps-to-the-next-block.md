# Jumps to the next block

Problem: Write machine code block by block without jumps that lead to the very next place.

Search words: fall-through, block layout, jump threading, linking

## Versions

- **A**: all jumps are written; later the needless ones are cut out one by one, and the code behind moves up each time
- **B** `wasmtime-010`: the last jumps written stay open; when the next block begins and is their goal, they are taken back or the condition is turned round
- **C** `croaring-018`: all jumps are written; one pass moves the kept parts and maps old places to new ones
- **D** `dolphin-193`: the number of the next block is compared before a jump is written. Not if the block that follows is not known yet when a block is written.

## Go straight to

- shape: most blocks go on at the next one: **D** (`dolphin-193`). Gain over A 2.0-128x, B 1.08-1.19x, C 1.88-2.3x.
  - If the block that follows is not known yet when a block is written: **B** (`wasmtime-010`). Gain over A 1.71-118x, C 1.64-2.0x.
- shape: most blocks go on somewhere else: **B** (`wasmtime-010`). Gain over A 1.35-47x, C 1.36-1.58x, D 0.90-0.97x. Slower than D in "12 blocks, short blocks, 3 of 10, per block" (compiled for plain x86-64).
- Anything else: **B** (`wasmtime-010`), the best over all measured cases without special needs. Gain over A 1.35-118x.

## Notes

- Fill in the distances of the jumps after the last block, when all places are final.
