# Rings of one size written in step

Problem: Write to many rings of the same size, a power of two, at the same place in each step.

Search words: cache associativity, conflict miss, aliasing

## Versions

- **A**: the rings lie one behind the other without space
- **B** `highway-091` + `dav1d-058`: one cache line of space between two rings
- **C** `highway-091`: four cache lines of space between two rings
- **D** `jemalloc-038`: a random number of cache lines between two rings
- **E**: the cells of the same moment lie side by side. Needs a storage order of its own.

## Go straight to

- size: up to about 8 rings: **A**. Gain over B 0.90-1.01x, C 0.90-1.03x, D 0.90-1.01x, E 0.90-0.96x. Slower than C in "8 rings of 1024" (compiled with AVX-512).
- size: 16 rings or more: **E**. Gain over A 2.3-4.4x, B 0.95-1.24x, C 0.95-1.23x, D 0.95-1.24x.
  - If the storage order is given: **D** (`jemalloc-038`). Gain over A 2.0-3.6x, B 1.00-1.01x, C 1.00-1.01x.
- Anything else: **D** (`jemalloc-038`), the best over all measured cases without special needs. Gain over A 0.99-3.6x.

## Notes

- See the path `many-delay-lines-with-feedback` if the lines have different lengths.
