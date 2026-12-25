# Rows without gaps read by a workgroup

Problem: Each workgroup copies a block of rows to shared memory and back, and works out row and column of every item, although the rows lie without gaps.

Search words: row stride, linear index, unroll, address calculation

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: row length and stride come as push constants; each access divides by the length and takes the remainder
- **B**: the same with length and stride as constants in the kernel. Not if the row length is known only when the kernel runs.
- **C** `vkfft-012` + `kfr-024`: the length is a push constant; the index of the first item is worked out once, and each further access adds the number of lanes
- **D** `vkfft-012`: constants; one start for the block, and the loop counter is added to it. Not if the row length is known only when the kernel runs.
- **E** `vkfft-012` + `kfr-024`: constants; the index moves on by the number of lanes. Not if the row length is known only when the kernel runs.
- **F** `vkfft-012`: constants, and no loop: every access stands in the code with its fixed distance from the first one. Not if the row length is known only when the kernel runs.

## Go straight to

- size: any: **F** (`vkfft-012`). Gain over A 4.2-4.5x, B 3.2-3.3x, C 2.8-3.1x, D 2.8-3.1x, E 2.8-3.1x.
  - If the row length is known only when the kernel runs: **C** (`vkfft-012` + `kfr-024`). Gain over A 1.47-1.49x.

## Notes

- C to F are right only if the stride equals the row length. Let the host test that and keep the general kernel for other strides.
- F needs a register for each load that is under way, so it takes many more registers than a loop. If the kernel holds much else, look for spills.
