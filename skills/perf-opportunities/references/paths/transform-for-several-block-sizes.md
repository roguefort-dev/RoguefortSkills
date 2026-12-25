# Transform for several block sizes

Problem: One compute kernel transforms blocks of any size up to a largest one, in shared memory that is as large as the largest block needs.

Search words: fft, specialization constant, pipeline variant

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the size is a push constant; every lane counts the number of stages in a loop
- **B**: size and number of stages are push constants
- **C** `highway-063`: size and number of stages are constants that are set when the pipeline is built; shared memory stays as large as before. Not if there are too many sizes for a kernel each.
- **D** `tan-008`: a kernel text for each size with both numbers in it; shared memory stays as large as before. Not if there are too many sizes for a kernel each.
- **E** `tan-008`: a kernel text for each size, with shared memory of exactly that size. Not if there are too many sizes for a kernel each.
- **F** `tan-008` + `fftw-020`: the same, and a generator writes the stages one after the other without a loop. Not if there are too many sizes for a kernel each.

## Go straight to

- size: any: **E** (`tan-008`). Gain over A 1.26-4.6x, B 1.26-4.4x, C 1.00-3.0x, D 1.00x, F 0.94-0.99x.
  - If there are too many sizes for a kernel each: **A**. Gain over B 0.95-1.00x.

## Notes

- See the path `small-transform-in-a-local-array` if each lane transforms a few values of its own.
- See the path `filter-with-sizes-as-arguments` if the kernel is a filter.
- Pipelines with constants take longer to build, the ones without loops longest. Build them before they are needed and keep them.
- Most of the gain for small blocks comes from the smaller shared memory, not from the constants.
- Not exactly the same result: within rounding.
