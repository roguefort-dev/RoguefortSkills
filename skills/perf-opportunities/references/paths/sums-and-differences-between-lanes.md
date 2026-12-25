# Sums and differences between lanes

Problem: In a Walsh-Hadamard transform inside a workgroup, every step replaces two numbers by their sum and difference, and the partner is in another lane.

Search words: subgroup shuffle, quad swap, butterfly, barrier

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one number in each lane; every step goes through shared memory with barriers
- **B** `vkfft-022`: each lane holds 8 or 16 numbers (the root of the length), so there is a single trip through shared memory
- **C** `ggmlvk-055`: subgroups of 32 lanes; steps wider than that stay inside a lane, all others fetch the number of the other lane directly. Not if the lanes of a subgroup cannot exchange values directly.
- **D** `ggmlvk-055`: the same with subgroups of 64 lanes. Not if the lanes of a subgroup cannot exchange values directly.
- **E** `ggmlvk-055`: subgroups of 64 lanes, but the step over 32 lanes goes through shared memory. Not if the lanes of a subgroup cannot exchange values directly.
- **F** `ffx-037`: subgroups of 64 lanes; the two nearest steps are swaps within four neighbouring lanes, the others go through shared memory. Not if the lanes of a subgroup cannot exchange values directly.
- **G** `ffx-037` + `ggmlvk-055`: subgroups of 64 lanes; the two nearest steps are swaps within four lanes, the others fetch directly. Not if the lanes of a subgroup cannot exchange values directly.

## Go straight to

- size: 64 numbers in a transform: **C** (`ggmlvk-055`). Gain over A 1.61x, B 1.25x, D 7.3x, G 7.3x.
  - If the lanes of a subgroup cannot exchange values directly: **B** (`vkfft-022`). Gain over A 1.28x.
- size: 256 numbers in a transform: **E** (`ggmlvk-055`). Gain over A 1.86x, B 2.1x, C 1.00x, F 1.00x.
  - If the lanes of a subgroup cannot exchange values directly: **A**. Gain over B 1.12x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `transform-inside-a-workgroup` if it is a Fourier transform, with factors between the steps.
- The driver of the test turned a fetch over 32 lanes in a subgroup of 64 into a loop over the lanes. That is why D and G are slow; ask for subgroups of 32 or send that step through shared memory.
- Ask for the subgroup size when the pipeline is built and do not leave it to the driver.
