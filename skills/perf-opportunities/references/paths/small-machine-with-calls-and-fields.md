# Small machine with calls and fields

Problem: Run small programs with loops, calls and reads of object fields on a machine written in software.

Search words: interpreter, register machine, threaded code, tail call

## Versions

- **A**: a stack machine: one switch for all operations, and each step tests the limits of the stack and the code
- **B** `netty-161`: the same, but the whole program is checked once and then runs without tests. Not if the code cannot be checked as a whole before it runs, and comes from strangers.
- **C** `sqlite-127` + `netty-161`: operations name registers instead of a stack; one switch, checked once. Not if the code cannot be checked as a whole before it runs, and comes from strangers.
- **D** `sqlite-127` + `netty-161` + `ppsspp-282` + `flycast-018`: registers, and each operation ends with its own jump to the next one through a table. Not if the language cannot promise that a call at the end of a function becomes a jump. Not if the code cannot be checked as a whole before it runs, and comes from strangers.
- **E** `sqlite-127` + `netty-161` + `sqlite-129` + `dolphin-005` + `ppsspp-221`: registers and one switch, but frequent pairs are one operation: constant and arithmetic, comparison and branch, field read and addition. Not if the code cannot be checked as a whole before it runs, and comes from strangers.
- **F** `sqlite-127` + `netty-161` + `ppsspp-282` + `flycast-018` + `sqlite-129` + `dolphin-005` + `ppsspp-221`: joined pairs, and a jump at the end of each operation. Not if the language cannot promise that a call at the end of a function becomes a jump. Not if the code cannot be checked as a whole before it runs, and comes from strangers.
- **G** `sqlite-127` + `netty-161` + `flycast-017`: each operation becomes a closure that holds its operands and returns the number of the next one. Not if the code cannot be checked as a whole before it runs, and comes from strangers.
- **H** `sqlite-127` + `netty-161` + `flycast-017` + `sqlite-129` + `dolphin-005` + `ppsspp-221`: closures for the joined pairs. Not if the code cannot be checked as a whole before it runs, and comes from strangers.

## Go straight to

- size: any: **F** (`sqlite-127` + `netty-161` + `ppsspp-282` + `flycast-018` + `sqlite-129` + `dolphin-005` + `ppsspp-221`). Gain over A 1.91-11x, B 1.54-11x, C 1.27-5.1x, D 1.18-1.87x, E 1.01-1.93x, G 1.83-9.0x, H 1.42-6.4x.
  - If the language cannot promise that a call at the end of a function becomes a jump: **E** (`sqlite-127` + `netty-161` + `sqlite-129` + `dolphin-005` + `ppsspp-221`). Gain over A 1.84-9.3x, B 1.48-5.5x, C 1.22-2.6x, G 1.82-7.7x, H 1.41-4.2x.
    - If the code cannot be checked as a whole before it runs, and comes from strangers: **A**.

## Notes

- See the path `formulas-on-a-stack-machine` if the program only runs formulas, without calls and objects.
- See the path `interpreted-sound-code-with-moves` if much of the code moves runs of cells by one place.
- The check must cover known operations, jumps that stay inside, field numbers, register numbers, and the depth of stack and calls. The check of this program did not cover registers and depth, since its code came from its own translator.
- Pairs are joined only if no jump leads to the second operation and nothing else reads the result of the first.
- One and the same source with one switch took up to twice the time in the build without AVX2 (C, arithmetic in a loop). The compiler arranges the switch in another way there.
- The same programs written directly in Rust were 3.5 to 17 times faster than F. If speed matters more than this, machine code has to be made.
