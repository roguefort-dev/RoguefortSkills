# Light made along a ray

Problem: Add up the light that a medium makes along a ray, weakened by the medium in front of it.

Search words: transmittance, ray march

## Versions

- **A**: for each step one exponential for its middle and one for its end
- **B** `arrow-077`: a mark says that the medium is the same everywhere: one formula for the whole ray; else as A
- **C**: the exact formula inside each step, with one exponential

## Go straight to

- shape: the medium changes along every ray: **C**. Gain over A 1.17-1.55x, B 1.17-1.57x.
- shape: the medium is the same along half of the rays or more: **B** (`arrow-077`). Gain over A 1.20-302x, C 0.85-246x. Slower than C in "light made on the way, cheap medium, 256 steps, 50% constant" (compiled with AVX-512).
- Anything else: **B** (`arrow-077`), the best over all measured cases without special needs. Gain over A 0.99-302x.

## Notes

- See the path `steps-through-a-volume-with-empty-space` if only the light that gets through is wanted.
- For a thin medium the formula needs a short series, or it divides by almost zero.
- Not exactly the same result: within the error of the steps; B and C are nearer to the true value than A.
