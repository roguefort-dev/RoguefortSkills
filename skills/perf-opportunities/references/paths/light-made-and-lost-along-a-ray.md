# Light made and lost along a ray

Problem: Compute how much light passes along a ray through a medium that is sampled in steps.

Search words: ray march, transmittance, optical depth, exp, delta tracking

## Versions

- **A**: the light is multiplied by an exponential at each step; the loop ends when almost nothing is left
- **B** `astcenc-050`: the exponents are added; one exponential at every 8th step for the early end, and one at the end
- **C**: the exponents are added and compared with the exponent of the limit; one exponential at the end
- **D** `astcenc-050`: the exponents are added over all steps, one exponential at the end, no early end
- **E** `box2d-035`: each step divides by one plus the exponent instead of an exponential. Not exact.
- **F** `arrow-077` + `astcenc-050`: a mark says that the medium is the same everywhere: one exponential for the whole ray; else as B

## Go straight to

- shape: the medium changes along half of the rays or more: **D** (`astcenc-050`). Gain over A 1.02-3.7x, B 1.32-5.0x, C 1.02-1.31x, E 0.73-3.7x, F 0.90-3.9x. Slower than E in "light that passes, cheap medium, 16 steps, 50% constant" (compiled for plain x86-64).
- shape: the medium is the same along every ray: **F** (`arrow-077` + `astcenc-050`). Gain over A 3.7-247x, B 11-238x, C 2.0-74x, D 1.64-58x, E 2.6-183x.
- Anything else: **F** (`arrow-077` + `astcenc-050`), the best over all measured cases without special needs. Gain over A 0.90-247x.

## Notes

- See the path `light-made-along-a-ray` if the medium also glows.
- See the path `steps-through-a-volume-with-empty-space` if a large part of the box is empty and could be left out.
- F needs a mark that says whether the medium is the same everywhere; the program that describes the medium can tell. Without the early end, D samples the whole ray, also behind a point where no light is left.
- Not exactly the same result: within the rounding of 32-bit numbers.
