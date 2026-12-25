# Jobs smaller than a subgroup

Problem: Many small jobs of 4 to 32 numbers each, such as short transforms, whose lanes exchange numbers at every stage, run on a graphics processor.

Search words: batch, idle lanes, hadamard, small fft

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a workgroup for each job, one lane for each number, subgroups of 64
- **B** `mesa-169`: 64 lanes in a group, which hold as many jobs as fit, subgroups of 64
- **C** `mesa-169`: 256 lanes in a group, which hold as many jobs as fit, subgroups of 64
- **D** `ggmlvk-059`: each lane has a whole job in its registers, with the stages written out, subgroups of 64
- **E** `ffx-049`: as A, with subgroups of 32
- **F** `ffx-049` + `mesa-169`: 32 lanes in a group, filled with jobs, subgroups of 32
- **G** `ffx-049` + `mesa-169`: as B, with subgroups of 32
- **H** `ffx-049` + `mesa-169`: as C, with subgroups of 32
- **I** `ffx-049` + `ggmlvk-059`: as D, with subgroups of 32

## Go straight to

- shape: jobs of 4 numbers: **D** (`ggmlvk-059`). Gain over A 12x, B 1.60x, C 1.10x, E 12x, F 1.76x, G 1.73x, H 1.74x, I 0.98x.
- shape: jobs of 8 numbers: **C** (`mesa-169`). Gain over A 5.6x, B 1.38x, D 1.09x, G 1.62x.
- shape: jobs of 32 numbers; size: a few million numbers, which the cache holds: **C** (`mesa-169`). Gain over A 1.47x, B 1.16x, D 1.48x, G 1.58x.
- shape: jobs of 32 numbers; size: tens of millions of numbers, beyond the cache: **A**. Gain over B 1.00x, C 1.00x, D 1.04x, E 1.01x, G 1.00x, H 1.00x, I 1.05x.
- Anything else: **C** (`mesa-169`), the best over all measured cases without special needs. Gain over A 1.00-10x.

## Notes

- See the path `groups-for-rows-shorter-than-a-subgroup` if the items of a job do not depend on each other.
- See the path `row-sums` if a job only adds up its numbers.
- In A to C and E to H the lanes exchange numbers through shared memory. The job was a Walsh-Hadamard transform of whole numbers, which has only additions; dearer jobs shift the limits.
