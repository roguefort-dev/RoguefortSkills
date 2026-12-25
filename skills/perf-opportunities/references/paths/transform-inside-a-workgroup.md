# Transform inside a workgroup

Problem: The stages of a Fourier transform of 256 to 4,096 points run inside one workgroup, and lanes hand values to each other through shared memory with barriers.

Search words: fft, radix, subgroup shuffle, stockham

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: radix 2, for 256 points: 128 lanes with 2 points each, a trip through shared memory between all stages
- **B**: radix 2, for 1,024 points: 512 lanes with 2 points each
- **C**: radix 2, for 4,096 points: 1,024 lanes with 4 points each, but a trip after every stage
- **D**: radix 2, for 4,096 points: 256 lanes with 16 points each, but still a trip after every stage
- **E**: radix 2, for 256 points: 64 lanes with 16 points each, several transforms in a workgroup
- **F** `vkfft-022` + `vkfft-023`: radix 4, 64 lanes: each lane does two stages in registers between two trips; first load and last store go straight between buffer and registers
- **G** `vkfft-022` + `vkfft-023`: radix 4, 256 lanes
- **H** `vkfft-022` + `vkfft-023`: radix 4, 1,024 lanes
- **I** `vkfft-022` + `vkfft-023`: radix 8, 64 lanes: three stages between two trips
- **J** `vkfft-022` + `vkfft-023`: radix 8, 256 lanes
- **K** `vkfft-022` + `vkfft-023`: radix 8, 512 lanes
- **L** `vkfft-022` + `vkfft-023`: radix 16, 64 lanes: four stages between two trips
- **M** `vkfft-022` + `vkfft-023`: radix 16, 256 lanes
- **N** `vkfft-022`: radix 4, 64 lanes, but the points also pass through shared memory after the load and before the store
- **O** `vkfft-022`: radix 16, 64 lanes, with the same two extra trips
- **P** `vkfft-022`: radix 16, 256 lanes, with the same two extra trips
- **Q** `ggmlvk-055`: 64 lanes fetch the values of other lanes directly, without shared memory. Not if the lanes of a subgroup cannot exchange values directly.
- **R** `ggmlvk-055`: the same, but the step over 32 lanes goes through shared memory. Not if the lanes of a subgroup cannot exchange values directly.
- **S** `ggmlvk-055`: subgroups of 32 lanes fetch the values of other lanes directly. Not if the lanes of a subgroup cannot exchange values directly.

## Go straight to

- size: 256 points: **A**. Gain over E 1.30x, F 0.96x, G 1.24x, I 1.11x, J 1.14x, L 1.01x, M 2.1x, N 0.97x, O 1.04x, Q 2.7x, R 1.21x, S 2.1x.
- size: 1,024 points: **O** (`vkfft-022`). Gain over B 1.36x, G 0.95x, L 0.96x, R 1.98x.
- size: 4,096 points: **M** (`vkfft-022` + `vkfft-023`). Gain over C 1.56x, D 1.72x, H 1.07x, K 1.03x, P 1.16x.

## Notes

- See the path `rows-of-a-batch-in-shared-memory` if the question is where the rows of a batch lie in shared memory.
- See the path `columns-of-a-matrix-in-shared-memory` if the question is where neighbouring columns lie in shared memory.
- See the path `transform-longer-than-shared-memory` if the points do not fit into shared memory, or each stage is a dispatch of its own.
- See the path `transform-result-in-wrong-order` if a pass or step of its own puts the result in order.
- With 256 points device memory sets the pace, and the radix hardly matters.
- The forms with few lanes put several short transforms into one workgroup, so that no lane is idle.
- A high radix needs many registers. If the kernel does more than the transform, look for spills.
- Not exactly the same result: within rounding.
