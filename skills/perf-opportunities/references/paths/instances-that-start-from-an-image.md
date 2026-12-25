# Instances that start from an image

Problem: Give each new instance a memory that begins with the same start data, run it, and throw its changes away.

Search words: copy-on-write, snapshot, mmap, fork, wasm

## Versions

- **A**: new memory from the system for each instance, all start data copied into it
- **B** `mgba-025`: the start data are mapped anew for each instance, private and copied by the system when a page is written
- **C**: the memory of the last instance is kept and the whole image is copied over it. Takes more memory.
- **D** `wasmtime-092`: the memory is kept; the system lists the pages that were written and only those are copied again. Takes more memory. Not if the system cannot list the pages that were written.

## Go straight to

- size: 64 KB of memory: **C**. Gain over A 11-17x, B 3.9-26x, D 1.22-6.3x.
  - If memory is tight: **B** (`mgba-025`). Gain over A 0.65-2.9x. Slower than A in "64 KB, 9 pages in 10 used, one instance" (compiled with AVX-512).
- size: 2 MB or more; rate: up to one page in 10 used: **D** (`wasmtime-092`). Gain over A 5.7-120x, B 1.60-4.1x, C 1.89-41x.
  - If memory is tight: **B** (`mgba-025`). Gain over A 2.0-68x.
- size: 2 MB or more; rate: nearly all pages used: **C**. Gain over A 5.6-7.3x, B 11-13x, D 2.9-3.7x.
  - If memory is tight: **A**. Gain over B 1.82-1.96x.
- Anything else: **B** (`mgba-025`), the best over all measured cases without special needs. Gain over A 0.51-68x. Slower than A in "32 MB, 9 pages in 10 used, one instance" (compiled with AVX-512).

## Notes

- C and D keep one memory for each instance that can run at the same time. Copy or clear every written page before the next instance starts, or it sees data of the one before.
- Measured on Windows, where the mapping is made and removed for each instance. A system that can drop the private pages of a mapping that stays makes B cheaper.
- The start data must not change while B has them mapped.
