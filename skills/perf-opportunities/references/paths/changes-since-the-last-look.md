# Changes since the last look

Problem: A reader walks over many elements and wants those that were changed since its last look; writes and look are counted together.

Search words: dirty, version counter, change detection, query

## Versions

- **A**: the time of the last change (64 bits) beside the time of the addition, all elements tested
- **B** `bevy-083`: the times of the last change in an array of their own, 64 bits
- **C** `bevy-083` + `bevy-064`: the same with 32 bits, compared by age, and a rare pass that limits the age
- **D** `bevy-083` + `bevy-064`: the same, 64 times tested together before one is looked at
- **E** `bevy-083` + `bevy-064` + `bevy-027`: the same, and the newest time of each block of 1,024 in front
- **F**: a byte for each element that the reader clears. Not if several readers look, each at times of its own.
- **G** `pebble-041`: a bit for each element and a summary bit for each word, cleared by the reader. Not if several readers look, each at times of its own.
- **H** `box2d-015`: a list of the changed numbers with a mark against doubles, sorted before the look. Not if several readers look, each at times of its own.

## Go straight to

- rate: one element in 50 or fewer is changed between two looks; order: spread out: **G** (`pebble-041`). Gain over A 4.1-136x, B 3.2-70x, C 3.2-70x, D 3.5-25x, E 3.6-15x, F 3.6-136x, H 0.86-2.5x. Slower than H in "4096 elements, 0.05% written, spread out" (compiled for plain x86-64).
  - If several readers look, each at times of its own: **E** (`bevy-083` + `bevy-064` + `bevy-027`). Gain over A 0.81-12x, B 0.60-6.2x, C 0.63-6.2x, D 0.72-2.1x. Slower than A in "4096 elements, 2% written, spread out" (compiled for plain x86-64), B in "4096 elements, 2% written, spread out" (compiled with AVX-512), C in "4096 elements, 2% written, spread out" (compiled with AVX-512), D in "4096 elements, 2% written, spread out" (compiled with AVX-512).
- rate: one element in 50 or fewer is changed between two looks; order: in a few runs: **G** (`pebble-041`). Gain over A 5.3-334x, B 5.2-165x, C 5.2-164x, D 2.1-55x, E 0.87-12x, F 9.5-305x, H 0.91-4.6x. Slower than E in "1048576 elements, 2% written in 4 runs" (compiled for plain x86-64).
  - If several readers look, each at times of its own: **E** (`bevy-083` + `bevy-064` + `bevy-027`). Gain over A 2.7-187x, B 2.7-92x, C 2.7-92x, D 1.04-28x.
- rate: nearly all elements are changed between two looks: **B** (`bevy-083`). Gain over A 1.01-1.30x, C 0.95-0.98x, D 0.88-0.96x, E 1.05-1.12x, F 1.10-1.13x, G 1.25-1.43x, H 1.62-1.68x. Slower than D in "4096 elements, all written" (compiled with AVX-512).
- Anything else: **E** (`bevy-083` + `bevy-064` + `bevy-027`), the best over all measured cases without special needs. Gain over A 0.81-187x. Slower than A in "4096 elements, 2% written, spread out" (compiled for plain x86-64).

## Notes

- See the path `writes-that-may-change-nothing` if many writes bring the value that is there already.
- Times of 32 bits start again from 0 one day: compare the newest time of a block (E) by age too and limit its age in the rare pass, or changes are missed.
