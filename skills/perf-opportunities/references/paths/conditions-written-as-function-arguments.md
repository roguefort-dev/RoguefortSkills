# Conditions written as function arguments

Problem: Run a language that writes "if" and "while" as calls with blocks (functions without variables of their own) as arguments.

Search words: smalltalk, inlining, closure, bytecode, interpreter

## Versions

- **A**: an object is made for each block, the message is looked up, the machine calls itself for the block
- **B** `cpython-082`: the same objects, but the machine pushes a record and goes on in the same loop
- **C**: the compiler names literal blocks in the instruction; the machine calls itself for them in the frame of the caller. Not if a class of the program may define anew what these calls do.
- **D** `supercollider-061`: the compiler writes literal blocks into the same function, with branches around them. Not if a class of the program may define anew what these calls do.

## Go straight to

- shape: conditions with short branches, also one inside the other: **D** (`supercollider-061`). Gain over A 1.14-1.30x, B 1.06-1.37x, C 0.97-1.11x.
  - If a class of the program may define anew what these calls do: **A**. Gain over B 0.91-1.05x.
- shape: short inner loops, or branches of about 40 operations:
  - Compiled for plain x86-64: **A**. Gain over B 0.95-1.07x, C 0.94-0.95x, D 0.95-0.99x.
  - Compiled with AVX-512 allowed: **B** (`cpython-082`). Gain over A 1.07-1.17x, C 1.02-1.07x, D 1.01-1.09x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- C and D work only for blocks that are written in place and have no variables of their own; other blocks still need the way of A or B.
- A and C call themselves for each nested block, so deep nesting uses the stack of the machine; B and D do not.
