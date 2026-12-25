# Filter output by a whole group

Problem: A compute kernel makes each output of a filter as one sum of products over all coefficients.

Search words: fir, dot product, subgroup add

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a group of 64 lanes for each output; the sums of the lanes are halved in shared memory, with a barrier for each step
- **B** `ggmlvk-059`: one lane computes a whole output
- **C**: the same as A with a group of 256 lanes
- **D** `ncnnvk-031`: a group of 64 lanes, all in one subgroup of 64: a subgroup addition gives the sum
- **E** `ncnnvk-031`: a group of 256 lanes: a subgroup addition, then one shared place for each subgroup

## Go straight to

- size: filters of up to about 1,000 coefficients: **B** (`ggmlvk-059`). Gain over A 1.16-11x, C 2.0-4.6x, D 0.98-7.1x, E 1.48-3.4x.
- size: filters of tens of thousands of coefficients: **E** (`ncnnvk-031`). Gain over A 1.30x, B 23-69x, C 1.02-1.03x, D 1.29-3.8x.
- Anything else: **D** (`ncnnvk-031`), the best over all measured cases without special needs. Gain over A 1.01-1.55x.

## Notes

- See the path `few-outputs-from-long-sums` if the rows are only added up.
- Subgroups of 64 lanes were asked for. With 32 lanes all versions of a group for each output took longer (`ffx-049`).
- Not exactly the same result: within rounding.
