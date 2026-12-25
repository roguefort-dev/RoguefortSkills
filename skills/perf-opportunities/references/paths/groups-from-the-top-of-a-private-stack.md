# Groups from the top of a private stack

Problem: Take a group of n pointers from the top of a stack that belongs to one thread.

Search words: memcpy, restrict, aliasing, inline, mempool cache

## Versions

- **A**: the smaller of the request and the stock is copied in a loop, the length is changed behind it, and then the rest is fetched elsewhere
- **B** `dolphin-163`: the same, but the new length is stored before the loop
- **C** `dpdk-069`: a first test asks whether the whole request fits; then the loop runs over the request, which is a constant after inlining
- **D** `dpdk-069` + `dolphin-163`: as C, with the new length stored before the loop
- **E** `dpdk-069` + `dolphin-163` + `zstd-048`: as D, and the pointers begin at the start of a cache line
- **F** `duckstation-226`: as A, but the code promises that output and stack do not overlap: a block copy, or groups of four loads before four stores. Not if the output may overlap the stack.
- **G** `dpdk-069` + `dolphin-163` + `duckstation-226`: as D with this promise. Not if the output may overlap the stack.
- **H** `dpdk-069` + `dolphin-163` + `duckstation-226` + `zstd-048`: as G, and the pointers begin at the start of a cache line. Not if the output may overlap the stack.

## Go straight to

- size: groups of 32, known when the program is compiled: **H** (`dpdk-069` + `dolphin-163` + `duckstation-226` + `zstd-048`). Gain over A 0.85-1.95x, B 0.89-2.2x, C 1.54-3.6x, D 1.63-3.6x, E 1.63-3.6x, F 0.98-2.4x, G 1.00-1.28x. Slower than A in "one stack, groups of 32, known, as stored" (compiled for plain x86-64), B in "one stack, groups of 32, known, as stored" (compiled for plain x86-64).
  - If the output may overlap the stack: **A**. Gain over B 0.99-1.10x, C 1.55-3.1x, D 1.64-3.1x, E 1.62-3.1x.
- size: groups of 8, known when the program is compiled: **H** (`dpdk-069` + `dolphin-163` + `duckstation-226` + `zstd-048`). Gain over A 1.81-2.7x, B 1.78-2.8x, C 1.87-2.8x, D 1.76-2.8x, E 2.0-3.0x, F 1.15-4.5x, G 0.98-1.46x.
  - If the output may overlap the stack: **A**. Gain over B 0.99-1.08x, C 1.00-1.12x, D 0.92-1.10x, E 0.92-1.18x.
- size: groups of 1 to 32, known only at the call; order: the last one put in comes out first: **C** (`dpdk-069`). Gain over A 1.03-1.21x, B 1.15-1.17x, D 0.92-1.00x, E 0.93-0.99x, F 1.14-1.19x, G 0.96-1.10x, H 0.96-1.12x.
- size: groups of 1 to 32, known only at the call; order: as they are stored: **G** (`dpdk-069` + `dolphin-163` + `duckstation-226`). Gain over A 1.27-1.77x, B 1.43-1.72x, C 1.22-1.40x, D 1.20-1.41x, E 1.20-1.38x, F 1.12-1.35x, H 0.93-1.01x.
  - If the output may overlap the stack: **C** (`dpdk-069`). Gain over A 1.05-1.26x, B 1.15-1.23x, D 0.97-1.01x, E 0.94-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- C and D alone can lose: with 32 pointers and no promise the compiler wrote 32 single moves, while the loop of A was still tested for overlap and done with vectors.
- Look at the machine code for the promise: references as arguments lost it when the function was inlined; a block copy of the language kept it.
- Whoever may see the stack from an interrupt or a signal must not find the new length before the copy is done.
