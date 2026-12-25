# Both sides of a branch load the same

Problem: Lanes of a compute kernel take different sides of a branch, and both sides load the same values and combine them in different ways.

Search words: divergence, if else, hoist, select

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each side has its own loads
- **B** `spirv-072`: the loads stand in front of the branch
- **C** `spirv-072`: the loads stand in front, both results are computed and one is selected

## Go straight to

- use: the values come from shared memory; order: lanes of one group take both sides: **B** (`spirv-072`). Gain over A 1.08-1.21x, C 1.00x.
- use: the values come from shared memory; order: neighbouring lanes take the same side: **A**. Gain over B 1.22-1.34x, C 1.22-1.35x.
- use: the values come from a buffer: **A**. Gain over B 1.00-1.01x, C 0.98-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.
