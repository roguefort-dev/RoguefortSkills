# Small transform in a local array

Problem: Each lane of a compute kernel transforms 8 to 32 values that it keeps in a local array.

Search words: walsh-hadamard, butterfly, unroll, scratch memory

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the number of values is a push constant, and loops run over the array
- **B** `highway-063`: the same loops with the number as a constant in the kernel. Not if the number of values is known only when the kernel runs.
- **C** `highway-063` + `fftw-020`: a generator writes every step without a loop; the array stays, all indices are constants. Not if the number of values is known only when the kernel runs.
- **D** `highway-063` + `fftw-020`: a generator writes every step without a loop, with a variable for each value. Not if the number of values is known only when the kernel runs.

## Go straight to

- size: any: **B** (`highway-063`). Gain over A 1.48-2.9x, C 1.00x, D 1.00x.
  - If the number of values is known only when the kernel runs: **A**.

## Notes

- See the path `transform-for-several-block-sizes` if the values lie in shared memory.
- See the path `filter-with-sizes-as-arguments` if the sizes that could be constants belong to a filter.
- With a constant length the driver unrolled the loops itself. If yours does not, look at the scratch memory that it reports and write the steps out.
