# Change only the lanes that a mask selects

Problem: Write only those of a group of neighbouring values that a mask selects.

## Versions

- **A**: a test and a store for each lane
- **B** `embree-028`: a loop over the set bits of the mask
- **C**: a masked store instruction. Needs AVX2.
- **D** `ispc-039`: load all lanes, blend, store all. Not if other threads may write the lanes that stay.
- **E** `eigen-054`: narrow stores of 4, 2 and 1 lanes. Not if the mask may select other lanes than the first ones.

## Go straight to

- hits: any: **D** (`ispc-039`). Gain over A 3.7-53x, B 5.7-18x, C 0.89-8.3x, E 0.89-24x. Slower than C in "change all lanes of an array: ns per group" (compiled with AVX-512), E in "change all lanes of an array: ns per group" (compiled with AVX-512).
  - If other threads may write the lanes that stay: **C**. Gain over A 0.61-58x, B 0.94-19x, E 0.15-25x. Slower than A in "change all lanes of an array: ns per group" (compiled for plain x86-64), E in "change all lanes of an array: ns per group" (compiled for plain x86-64).
    - On a processor without AVX2: **B** (`embree-028`). Gain over A 0.50-3.0x, E 0.13-1.35x. Slower than A in "change all lanes of an array: ns per group" (compiled for plain x86-64), E in "change all lanes of an array: ns per group" (compiled for plain x86-64).

## Notes

- See the path `lanes-that-a-mask-selects-in-memory` if the values are only read.
- The full store also writes the lanes that stay, with their old value: that memory must be writable.
