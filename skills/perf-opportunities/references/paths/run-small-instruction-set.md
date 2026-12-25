# Run small instruction set

Problem: Run programs of a small processor with 32-bit instructions and 16 registers, without making machine code.

Search words: threaded code, interpreter, decoded cache, computed goto

## Versions

- **A**: read an instruction, take it apart, and run it in a switch; the program counter stays in the structure of the machine
- **B** `duckstation-021`: the same, but the program counter and the number of steps are local variables of the loop
- **C** `melonds-057` + `ares-037`: instructions are translated once into blocks (a list of functions with their numbers taken apart); a hash map finds the block for an address. Not if a program can change its own code and nobody throws away the translated blocks.
- **D** `melonds-057` + `ares-037` + `flycast-222`: the same, but a table with an entry for each word of the largest memory finds the block. Not if a program can change its own code and nobody throws away the translated blocks. Takes more memory.
- **E** `melonds-057` + `flycast-222`: the same table and blocks, but a switch runs the instructions that were taken apart. Not if a program can change its own code and nobody throws away the translated blocks. Takes more memory.
- **F** `melonds-057` + `ares-037` + `flycast-222` + `melonds-087`: as D, and a load or store has a function for the region of memory that it met when it was translated. Not if a program can change its own code and nobody throws away the translated blocks. Takes more memory.

## Go straight to

- size: loops of a few blocks; rate: run many times: **B** (`duckstation-021`). Gain over A 1.12x, C 1.44-1.63x, D 1.42x, E 1.23-1.34x, F 1.27-1.38x.
- size: loops of hundreds of blocks; rate: run many times: **B** (`duckstation-021`). Gain over A 1.02-1.15x, C 1.16-1.36x, D 0.97-1.08x, E 0.96-1.11x, F 0.93-1.04x.
- size: tens of thousands of blocks; rate: run once to three times: **A**. Gain over B 0.99-1.00x, C 2.6-5.5x, D 1.64-3.5x, E 1.77-3.3x, F 1.64-3.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `effort-for-functions-that-get-hot` to decide which parts are worth a translation.
- Translated blocks gained little or nothing here, because each instruction is still reached by a call or a switch. Machine code was not measured.
- Instructions with fixed fields are taken apart with a few shifts, so keeping them ready gained nothing. The gain of blocks comes with machine code, or with instructions that are hard to take apart.
- The time holds the making of the blocks.
- In B the program counter must be written back before anything else reads it: an interrupt, an exception, or a function that is called from the loop.
