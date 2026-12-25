# Long jump out of generated code

Problem: Enter generated code, and leave it from any depth straight back to the place of entry.

Search words: longjmp, trampoline, unwind, exit stub

## Versions

- **A**: setjmp and longjmp of the C library, which unwinds the frames in between (Windows)
- **B**: the same functions with the frame given as zero, so that nothing is unwound
- **C** `pcsx2-206`: two short routines of your own that save and restore only the registers a function must keep, the stack pointer and the return address; the entry to the generated code saves the same registers once more
- **D** `pcsx2-206` + `pcsx2-253`: the same routines, but the entry to the generated code saves nothing and only sets the stack right

## Go straight to

- size: any: **C** (`pcsx2-206`). Gain over A 66x, B 2.4x, D 0.96x.

## Notes

- B, C and D are wrong if a function between entry and exit holds a lock or memory that it frees when it returns.
- D is right only if the generated code is never left by a normal return.
- Where the system checks return addresses with a second stack, that stack has to be set back as well.
- C and D do not bring back the control bits for real numbers (rounding mode); setjmp and longjmp on Windows do. If the generated code changes them, save them as well.
- Not exactly the same result: within clean-up code: only A runs the handlers of the frames that are jumped over.
