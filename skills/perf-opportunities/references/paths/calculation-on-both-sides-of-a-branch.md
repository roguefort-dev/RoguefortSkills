# Calculation on both sides of a branch

Problem: Both sides of a branch compute the same value and then use it differently.

Search words: hoist, common subexpression, tail merging

## Versions

- **A**: the value is computed inside both sides
- **B** `spirv-072`: the value is computed once in front of the branch
- **C** `spirv-072` + `nginx-096`: the value once in front, and a selection between the two results in place of the branch
- **D** `duckdb-095`: lanes only: both sides are always computed and joined with masks
- **E** `spirv-072` + `nginx-096` + `box2d-030`: lanes only: as C, but one test skips a group in which no lane needs the value

## Go straight to

- shape: vector code with eight lanes; hits: nearly every group needs the value: **C** (`spirv-072` + `nginx-096`). Gain over A 0.97-2.0x, B 0.95-2.0x, D 0.94-2.0x, E 0.98-1.04x.
- shape: vector code with eight lanes; hits: most groups need nothing; size: data in the caches: **E** (`spirv-072` + `nginx-096` + `box2d-030`). Gain over A 1.26-1.51x, B 1.35-3.4x, C 1.56-3.5x, D 1.50-6.8x.
- shape: vector code with eight lanes; hits: most groups need nothing; size: data far larger than the caches: **C** (`spirv-072` + `nginx-096`). Gain over A 1.42-1.94x, B 1.56-1.98x, D 1.02-1.84x, E 1.36-1.64x.
- shape: one item at a time: **C** (`spirv-072` + `nginx-096`). Gain over A 0.95-19x, B 0.99-20x.
- Anything else: **C** (`spirv-072` + `nginx-096`), the best over all measured cases without special needs. Gain over A 0.36-19x. Slower than A in "eight lanes, dear value, nine groups in ten need nothing, 4096 items" (compiled for plain x86-64).

## Notes

- For one item at a time the compiler may already move the value and remove the branch; look at the machine code first.
