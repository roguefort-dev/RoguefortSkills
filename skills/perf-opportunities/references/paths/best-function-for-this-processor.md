# Best function for this processor

Problem: Call the version of a short function that suits the processor on which the program runs.

Search words: runtime dispatch, cpuid, function pointer, ifunc

## Versions

- **A**: the processor is asked with its instruction (cpuid) in every call
- **B**: the library is asked in every call; it remembers the answer
- **C**: the answer is kept as a number, with a branch in every call
- **D** `volk-003`: a pointer that first points to a chooser, which puts the best function in its place
- **E**: a pointer in a cell that is set at the first use and tested in every call
- **F** `dolphin-335`: a pointer that is set at the start of the program
- **G** `dolphin-099`: the question is asked once, before the loop over all calls
- **H**: the program is built for this processor, with a direct call. Not if one program must run on different processors.

## Go straight to

- size: any: **D** (`volk-003`). Gain over A 2.7-468x, B 1.00-1.10x, C 0.99-1.06x, E 1.00-1.08x, F 1.00x, G 1.06-2.8x, H 0.99-1.00x.

## Notes

- See the path `kernel-for-this-processor` if a whole table of kernels is chosen, or the choice is guarded by a lock or a once cell.
- All versions but A are nearly alike. Take the one that fits your code.
- With a pointer that sets itself (D) several threads may choose at once: this is harmless only if the pointer is read and written atomically.
- The question must cover the system too: an instruction set can be present in the processor and switched off by the system.
- The versions of the function must give the same result themselves: with real numbers, fused multiply-add rounds differently.
