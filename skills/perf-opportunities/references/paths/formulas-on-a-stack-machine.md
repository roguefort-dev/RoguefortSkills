# Formulas on a stack machine

Problem: Run formulas that were translated into code for a small virtual machine.

Search words: bytecode, interpreter, superinstruction, register machine

## Versions

- **A**: a loop with one central switch; every value goes through a stack in memory
- **B** `cpython-085`: the same, but the top value of the stack stays in a register
- **C** `ppsspp-282`: each operation ends with its own jump to the next one
- **D** `cpython-085` + `ppsspp-282`: top value in a register, and a jump for each operation
- **E** `sqlite-127`: no stack: each instruction names the slots of its operands and of its result
- **F** `sqlite-127` + `ppsspp-282`: named slots, and a jump for each operation
- **G** `sqlite-129` + `cpython-085`: "load a variable and calculate" is one instruction, top value in a register
- **H** `flycast-017`: each step is a record with a function pointer and its slots; a loop calls one after the other
- **I** `flycast-017` + `ares-037`: the same records, but each function calls the next one as its last action

## Go straight to

- size: any: **I** (`flycast-017` + `ares-037`). Gain over A 1.43-2.6x, B 1.40-2.5x, C 1.46-2.6x, D 1.40-2.6x, E 0.95-1.47x, F 1.07-1.47x, G 1.07-2.2x, H 1.13-2.5x.

## Notes

- See the path `interpreted-sound-code-with-moves` if much of the code moves runs of cells by one place.
- See the path `run-small-instruction-set` if the program is written for a processor with registers.
- See the path `small-machine-with-calls-and-fields` if the code also has loops, calls and objects with fields.
- I needs calls in last place that become jumps, or formulas short enough for the call stack; so do C, D and F where a language has no jump to a stored address.
- Making the code for each machine is not part of the times; it counts if a formula runs only a few times.
