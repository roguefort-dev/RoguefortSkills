# Call as the last step of a function

Problem: An interpreter runs functions that end with a call of another function, and the frame of the caller waits only to hand the result on.

Search words: tail call, stack frame, recursion, trampoline

## Versions

- **A**: every call takes a new frame from a free list
- **B** `speexdsp-052`: the frames lie one behind the other on one stack
- **C** `supercollider-063`: the frame of the caller goes back to the free list before the new one is taken. Not if callers must show up in a stack trace, or if something still points into their frame.
- **D** `supercollider-063`: the arguments are written into the frame of the caller, which is used again. Not if callers must show up in a stack trace, or if something still points into their frame.
- **E** `supercollider-063` + `speexdsp-052`: one stack, and the frame is used again. Not if callers must show up in a stack trace, or if something still points into their frame.
- **F** `sqlite-116`: the compiler turns a call of the function itself into moves and a branch to its start. Not if callers must show up in a stack trace, or if something still points into their frame.
- **G** `sqlite-116`: the same with one instruction for moves and branch. Not if callers must show up in a stack trace, or if something still points into their frame.

## Go straight to

- shape: several functions call each other: **D** (`supercollider-063`). Gain over A 1.29-1.97x, B 1.20-1.40x, C 0.98-1.26x, E 0.98-1.01x.
  - If callers must show up in a stack trace, or if something still points into their frame: **B** (`speexdsp-052`). Gain over A 1.07-1.41x.
- shape: a function calls itself: **D** (`supercollider-063`). Gain over A 1.30-2.0x, B 1.22-1.46x, C 1.00-1.30x, E 0.99-1.05x, F 1.32-2.7x, G 1.66-1.98x.
  - If callers must show up in a stack trace, or if something still points into their frame: **B** (`speexdsp-052`). Gain over A 1.07-1.40x.
- Anything else: **B** (`speexdsp-052`), the best over all measured cases without special needs. Gain over A 1.07-1.41x.

## Notes

- Read all arguments before the first one is written into the frame.
- The compiler marks the calls whose result is returned at once; a frame that is still referred to gets a mark and is kept.
- B and E as measured have a stack of fixed size and no test for its end: add one.
- A frame that is used again still holds old values: set those that are no arguments to their start value.
