# Floats added to shared cells

Problem: Many lanes add floats to shared cells, the device has no atomic addition of floats, and the cells must be zero again afterwards.

Search words: histogram, scatter add, compare exchange, fixed point

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a loop of compare and swap on the bits of the float; a pass of its own clears the cells
- **B** `jolt-080`: each value is scaled to a whole number and added with an integer atomic; then a pass turns the sums into floats and another one clears
- **C** `tan-010` + `jolt-080`: the same, but the pass that turns the sums into floats also clears the cells
- **D** `tan-010` + `jolt-080`: as C, but each group first gathers its scaled sums in shared memory
- **E**: every lane has float sums of its own for all cells, and a second pass adds them. Takes more memory.
- **F**: the loop of compare and swap, with the clearing in the pass that reads the sums
- **G** `meshopt-078`: the additions are sorted into lists by cell beforehand, and one lane adds up each cell. Takes more memory.

## Go straight to

- size: few cells (about 64): **D** (`tan-010` + `jolt-080`). Gain over A 762x, B 1.47x, C 1.43x, E 7.6x.
- size: many cells (tens of thousands): **B** (`jolt-080`). Gain over A 2.5x, C 0.99x, F 2.5x, G 3.2x.
- Anything else: **B** (`jolt-080`), the best over all measured cases without special needs. Gain over A 2.5-519x.

## Notes

- Choose the scale so that the largest sum fits into 32 bits. The sum of whole numbers does not depend on the order; A gives other last bits in each run.
- The time of G is without the making of the lists.
- Not exactly the same result: within the rounding of each value to the scale.
