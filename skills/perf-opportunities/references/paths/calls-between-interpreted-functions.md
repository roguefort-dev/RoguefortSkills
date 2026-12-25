# Calls between interpreted functions

Problem: The main loop of an interpreter meets a call: arguments go to the called function, which needs room for its values.

Search words: stack frame, coroutine, free list, bytecode

## Versions

- **A**: arguments are packed into a new list, a new record is made, and the main loop calls itself
- **B** `cpython-123`: the called function gets address and number of the arguments; the record is still new, the main loop calls itself. Not if interpreted calls can nest deeply: each one uses the stack of the machine.
- **C** `cpython-123` + `speexdsp-052`: the same, the records lie on one long stack in pieces. Not if interpreted calls can nest deeply: each one uses the stack of the machine.
- **D** `cpython-082`: the main loop goes on with a new record from the allocator and does not call itself
- **E** `cpython-082` + `seastar-044`: the same, records come from a list of free ones
- **F** `cpython-082` + `speexdsp-052`: the same loop, the records lie on one long stack in pieces

## Go straight to

- size: any:
  - Compiled for plain x86-64: **C** (`cpython-123` + `speexdsp-052`). Gain over A 3.7-7.9x, B 2.7-5.7x, D 2.2-4.7x, E 1.50-1.55x, F 1.21-1.69x.
    - If interpreted calls can nest deeply: each one uses the stack of the machine: **F** (`cpython-082` + `speexdsp-052`). Gain over A 2.2-6.5x, D 1.29-3.3x, E 0.91-1.26x.
  - Compiled with AVX-512 allowed: **F** (`cpython-082` + `speexdsp-052`). Gain over A 2.9-9.4x, B 2.2-5.4x, C 0.98-1.45x, D 1.63-3.9x, E 1.13-1.28x.

## Notes

- Values of the called function that are no arguments must be set to their start value, because the room is used again.
- Something that outlives the call, such as a closure or a stopped generator, needs a copy of its record.
- A function whose record is larger than a piece of the stack needs a piece of its own: C and F as measured do not test for it.
