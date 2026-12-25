# Size of generated blocks

Problem: Generated code: each block sets 160 bytes of state to values that are known when the block is made.

Search words: constant propagation, dead store, vector store, code size

## Versions

- **A**: one store instruction with its constant for each word
- **B** `pcsx2-246`: the values stand in a table before the block, and all blocks jump to one shared routine that copies it with wide registers

## Go straight to

- size: a few blocks in use: **A**. Gain over B 0.97-0.98x.
- size: hundreds of blocks or more in use: **B** (`pcsx2-246`). Gain over A 1.39-1.53x.
- Anything else: **B** (`pcsx2-246`), the best over all measured cases without special needs. Gain over A 1.02-1.53x.

## Notes

- See the path `rare-checks-in-generated-code` if every block repeats checks that nearly never fail.
- See the path `table-read-by-generated-code` if the blocks read a table at a fixed address.
- Measured on x86-64, blocks called in random order. The gain comes from less code: with few blocks both fit into the instruction cache.
