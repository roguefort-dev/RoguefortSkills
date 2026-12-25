# Shape for each block

Problem: Find the cheapest way to cut a square block into parts, when the cost of every part of every shape has to be worked out from its samples.

Search words: variance, integral image, superblock, av1

## Versions

- **A**: every part of every shape is worked out
- **B** `x264-006`: a shape is given up as soon as its parts cost more than the best shape so far
- **C** `x264-005` + `x264-006`: the same, but the least price of the parts still to come is added before the comparison
- **D** `pcsx2-086`: a part that several shapes have in common is worked out once and its result copied
- **E** `pcsx2-086` + `x264-006`: both: common parts once, and a shape is given up early
- **F** `fftw-009`: every result goes into a small hash table under place and size of the part
- **G** `svtav1-006` + `x264-006`: coarse cuts come first, and their costs decide which finer cuts are tried; a shape is given up early as in B. Not exact.
- **H** `svtav1-051` + `x264-006`: a shape is given up early as in B, and nothing finer is tried once hardly any sample of a block lies far from its fit. Not exact.
- **I** `x264-006`: after half of the parts the cost of the whole shape is estimated, and the shape is given up if this is too high. Not exact.

## Go straight to

- shape: flat pictures, in which one part fits a whole block: **H** (`svtav1-051` + `x264-006`). Gain over A 48-92x, B 17-48x, C 1.03-15x, D 31-58x, E 11-31x, F 32-61x, G 3.2-9.0x, I 15-39x.
  - If the result must be exact: **C** (`x264-005` + `x264-006`). Gain over A 4.1-82x, B 2.4-24x, D 2.6-52x, E 1.53-16x, F 2.7-55x.
- shape: smooth pictures: **C** (`x264-005` + `x264-006`). Gain over A 1.75-6.1x, B 1.54-3.6x, D 1.11-3.9x, E 0.98-2.4x, F 1.14-4.1x, G 0.89-1.47x, H 0.94-1.36x, I 1.41-3.3x. Slower than G in "smooth, price 60: ns per sample" (compiled for plain x86-64).
- shape: pictures with detail or noise: **D** (`pcsx2-086`). Gain over A 1.57-1.58x, B 1.48-1.64x, C 0.96-1.59x, E 0.93-1.06x, F 1.03-1.05x, G 0.93-1.23x, H 1.44-1.63x, I 1.32-1.59x.
- Anything else: **C** (`x264-005` + `x264-006`), the best over all measured cases without special needs. Gain over A 0.99-82x.

## Notes

- B and C need costs that are never negative, and C needs a price for the parts to come that is never too high. Else they can miss the best shape.
- Loss of the approximate versions: G lost most on pictures with detail when a part is cheap, H on smooth pictures when a part is dear (more than a tenth there), and I lost less than a hundredth everywhere.
- On pictures with detail or noise H saves nothing over B, and I little.
- The table of F must be emptied for each block.
