# Translated loop in machine code

Problem: Run a program that was made for another processor by translating its blocks into machine code of this one, with loops that run often.

Search words: dynamic recompiler, block linking, emulation, dispatcher

## Versions

- **A**: no translation: an interpreter goes through instructions that are decoded already
- **B** `flycast-025`: a block becomes a row of calls, one for each instruction, to the function that the interpreter has for this kind of instruction
- **C** `pcsx2-058` + `dolphin-069`: the work of each instruction is written into the block; the registers of the program stay in memory
- **D** `pcsx2-058` + `dolphin-119`: the same, and the loop that finds the next block is made in machine code too and jumps to the blocks
- **E** `pcsx2-058` + `dolphin-119`: the same, and a block jumps straight to the next one when that is known
- **F** `pcsx2-058` + `dolphin-119` + `duckstation-021`: the same, and registers of the program are kept in registers of the processor within a block
- **G** `pcsx2-058` + `dolphin-119` + `duckstation-021` + `melonds-080`: the same, and a register that is about to be overwritten is not loaded
- **H** `pcsx2-058` + `dolphin-119` + `duckstation-021` + `melonds-080` + `duckstation-135`: the same, and a value that is overwritten before anybody reads it is not written to memory
- **I** `pcsx2-058` + `dolphin-119` + `duckstation-021` + `melonds-080` + `duckstation-135` + `flycast-004`: the same, and instructions whose results nobody reads are left out
- **J** `pcsx2-058` + `dolphin-119` + `duckstation-021` + `melonds-080` + `duckstation-135` + `flycast-004` + `flycast-099` + `dolphin-299`: the same, and values that are known while translating are written into the code as constants
- **K** `pcsx2-058` + `dolphin-119` + `duckstation-021` + `melonds-080` + `duckstation-135` + `flycast-004` + `flycast-099` + `dolphin-299` + `dolphin-113` + `dolphin-011` + `dolphin-195`: the same, with cheap forms for a multiplication by a constant, without needless moves, and with a comparison and the branch behind it as one
- **L** `pcsx2-058` + `dolphin-119` + `ppsspp-292` + `melonds-080` + `duckstation-135` + `flycast-004` + `flycast-099` + `dolphin-299` + `dolphin-113` + `dolphin-011` + `dolphin-195`: the same, but the registers of the program that are used most have a fixed register of the processor in all blocks and are not written back between them

## Go straight to

- size: any: **L** (`pcsx2-058` + `dolphin-119` + `ppsspp-292` + `melonds-080` + `duckstation-135` + `flycast-004` + `flycast-099` + `dolphin-299` + `dolphin-113` + `dolphin-011` + `dolphin-195`). Gain over A 17-86x, B 23-67x, C 5.9-12x, D 2.5-4.9x, E 2.2-4.6x, F 2.1-4.2x, G 1.89-4.1x, H 1.93-3.9x, I 1.75-2.2x, J 1.36-2.1x, K 1.19-1.49x.

## Notes

- See the path `memory-access-in-translated-code` for loads and stores of the program.
- See the path `call-from-translated-code` for instructions that need a helper function.
- See the path `choice-by-data-in-translated-code` for an instruction that chooses between two values.
- See the path `comparison-result-in-translated-code` for a comparison whose result is kept as 0 or 1.
- See the path `trace-hook-in-translated-code` for tests of switches that hardly ever change.
- The time for the translation is not in the numbers. Code that runs only a few times is better interpreted.
- The largest steps from one version to the next were B to C (a call for each instruction against work in place), then D (the loop in machine code) and I (instructions left out).
- In L every exit from the machine code, such as a call or a fault, must write the fixed registers back first.
- The blocks were made at random and hold many results that nobody reads. In a program from a good compiler I gains less.
- Measured with 4, 40 and 400 blocks and an own small translator for x86-64. Each result was compared with the interpreter.
- The programs used about ten registers for nearly all of their work, and L gave a fixed register to each of these. With more registers in use some must stay in memory.
