# Next event of a register

Problem: Find the next place behind a given place where a register is used, in code in which a call uses a fixed set of registers at once.

Search words: register allocation, live range, interval, use position

## Versions

- **A**: a list of places for each register; for each instruction all 32 registers are tested
- **B** `dolphin-173`: the same lists, but only the set bits of the instruction's register mask are visited
- **C** `dolphin-173` + `dotnet-186`: a call is written once, as a place with its register mask, into a list of its own; the answer is the smaller one of the two lists
- **D**: no lists: the register masks are read from instruction to instruction until the bit is set
- **E**: a table, filled from the end, that holds the next place of every register for every instruction. Takes more memory.
- **F**: the same table; each row of 128 bytes is written with 4 vectors of 32 bytes. Needs AVX2. Takes more memory.

## Go straight to

- rate: one question for each instruction; shape: no calls:
  - Compiled for plain x86-64: **F**. Gain over A 3.5-4.4x, B 1.70-2.0x, C 1.81-2.1x, D 2.6x, E 1.87-2.1x.
    - On a processor without AVX2: **B** (`dolphin-173`). Gain over A 2.0-2.2x, C 1.06x, D 1.30-1.54x, E 1.03-1.10x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 3.5-4.3x, B 1.74-2.1x, C 1.88-2.2x, D 2.8-2.9x, F 1.14-1.24x.
    - If memory is tight: **B** (`dolphin-173`). Gain over A 2.0-2.1x, C 1.07-1.08x, D 1.40-1.60x.
- rate: one question for each instruction; shape: many calls: **F**. Gain over A 2.9-4.0x, B 1.58-2.3x, C 2.2-3.0x, D 1.16-1.64x, E 0.86-1.89x. Slower than E in "200 instructions, 1 in 12 a call, 1 questions each" (compiled with AVX-512).
  - On a processor without AVX2: **D**. Gain over A 2.1-3.1x, B 1.15-1.92x, C 1.53-2.4x, E 1.13-1.23x.
- rate: six questions for each instruction: **F**. Gain over A 3.0-6.2x, B 1.83-5.0x, C 2.0-6.8x, D 5.1-11x, E 0.84-1.68x. Slower than E in "100000 instructions, no calls, 6 questions each" (compiled with AVX-512).
  - On a processor without AVX2: **E**. Gain over A 2.0-4.1x, B 1.24-3.3x, C 1.34-4.3x, D 3.7-6.9x.
    - If memory is tight: **B** (`dolphin-173`). Gain over A 1.20-1.64x, C 1.05-1.41x, D 1.14-5.5x.
- use: the lists must be small; shape: many calls (fewest an instruction): **C** (`dolphin-173` + `dotnet-186`). Gain over A 1.98-6.5x.
- Anything else: **B** (`dolphin-173`), the best over all measured cases without special needs. Gain over A 1.20-2.2x.

## Notes

- A, B and C keep a place in each list, so the questions must go forward through the code.
