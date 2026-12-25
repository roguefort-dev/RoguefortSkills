# Register machine that checks memory

Problem: An interpreter runs a program in which each access to memory adds an offset to an address and tests it against the size of the memory.

Search words: superinstruction, wasm, bounds check, opcode, guard page

## Versions

- **A**: four instructions for an access: widen the address, add the offset, test, load or store; each operand has a byte or a word of its own
- **B** `sqlite-129`: one instruction does all four steps
- **C** `redis-065`: four instructions; three operands are packed into two bytes, and small offsets take one byte
- **D** `sqlite-129` + `redis-065`: one instruction for the access, with packed operands and small offsets in one byte
- **E** `ppsspp-221` + `melonds-081`: two instructions: widen and add, test and load
- **F** `luajit-123`: four instructions, and the first byte of an offset tells its length

## Go straight to

- use: time; size: a loop of up to about 1,500 steps; rate: most steps use memory: **D** (`sqlite-129` + `redis-065`). Gain over A 1.97-2.9x, B 1.04-1.19x, C 2.3-2.8x, E 1.67-2.0x, F 1.46-2.1x.
- use: time; size: tens of thousands of steps in a row, or few steps use memory: **B** (`sqlite-129`). Gain over A 1.09-1.40x, C 1.15-1.53x, D 0.85-1.07x, E 1.05-1.18x, F 1.14-1.55x. Slower than D in "a loop of 1500 steps, 3 of 20 steps use memory, per step" (compiled with AVX-512).
- use: bytes of the program (fewest bytes for each step): **D** (`sqlite-129` + `redis-065`). Gain over A 1.68-2.5x, B 1.39-1.50x, C 1.32-2.1x, E 1.50-1.89x, F 1.57-2.2x.
- Anything else: **B** (`sqlite-129`), the best over all measured cases without special needs. Gain over A 1.09-2.7x.

## Notes

- See the path `guard-zones-between-regions` if the test of each access is to be replaced by pages that cannot be read.
- The sum of address and offset must be worked out in 64 bits, or it can wrap around and pass the test.
- Packed operands need more shifts and masks for each instruction: they pay only where fewer instructions are run as well.
- If the test fails, nothing may be written. Debuggers and error messages must know the joined instructions.
