# Table read by generated code

Problem: Generated code reads a table at a fixed address many times in each block.

Search words: rip-relative, constant pool, addressing mode, base register

## Versions

- **A**: the 64-bit address is loaded into a register before each read
- **B** `dolphin-132`: the table lies below 2 GB, and its address stands inside the read instruction. Not if the table cannot be placed below 2 GB.
- **C** `dolphin-132`: the address is made relative to the place in the code. Not if the table cannot lie within 2 GB of the code.

## Go straight to

- size: up to hundreds of blocks in use: **A**. Gain over B 0.97-1.00x, C 0.99-1.00x.
- size: thousands of blocks in use: **B** (`dolphin-132`). Gain over A 1.16-1.17x, C 1.14-1.15x.
  - If the table cannot be placed below 2 GB: **A**. Gain over C 0.97-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `size-of-generated-blocks` if every block sets the same state.
- Test that the table lies where the short form can reach it when the code is made, or a change of the memory layout gives wrong addresses.
