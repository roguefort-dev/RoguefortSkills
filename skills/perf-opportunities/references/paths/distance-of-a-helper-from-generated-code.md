# Distance of a helper from generated code

Problem: Generated code calls a helper function.

Search words: far call, code size, trampoline, indirect call, literal pool

## Versions

- **A**: the full address is loaded into a register, then a call through the register
- **B** `dolphin-233`: a direct call with a distance of 32 bits

## Go straight to

- size: any: **A**. Gain over B 1.00x.

## Notes

- B needs the code and the helper within 2 GB of each other: reserve the memory for generated code near the program.
- The timing is of a small loop. The shorter code of B counts more in a program whose code does not fit the instruction cache.
