# Status bits that are soon overwritten

Problem: An interpreter that calls one function for each operation of a simulated processor keeps four status bits, which are mostly overwritten before they are read.

Search words: lazy flags, emulation, condition codes, flags, liveness

## Versions

- **A**: each operation works out all of its status bits and stores them
- **B** `melonds-079`: one pass from the end of a block marks the bits that are read; an operation gets a function that works out only those. Not if a block of operations runs only once.
- **C** `melonds-079`: the same pass before every run of a block
- **D** `dolphin-148`: the last result and the operands are stored; a reader works out the bit that it needs

## Go straight to

- use: many different blocks in turn: **A**. Gain over B 1.03-1.13x, C 1.30-1.93x, D 0.99-1.07x.
- use: a loop over a few blocks; rate: about 2% of the operations read a bit: **A**. Gain over B 1.77-2.2x, C 2.1-2.3x, D 1.03-1.19x.
- use: a loop over a few blocks; rate: 15% of the operations or more read a bit:
  - Compiled for plain x86-64: **D** (`dolphin-148`). Gain over A 1.10-1.19x, B 1.20-1.39x, C 1.61-1.75x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.20-1.34x, C 1.64-1.71x, D 0.89-1.02x. Slower than D in "a loop over 4 blocks of 32, half read a bit" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- This is an interpreter with a call for each operation. Machine code made for a block was not measured, although the techniques come from there: no advice on this page is meant for it.
- At the end of a block all bits count as read. An interrupt inside a block needs them too.
- B works out less than A and was still slower, most of all in a loop over four blocks where few operations read a bit. The reason was not found.
