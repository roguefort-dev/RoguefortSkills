# Weak lights tested by chance

Problem: Add up the light of many lamps at a point; for each lamp a costly test tells whether it can be seen.

Search words: light sampling, shadow ray, reservoir, many lights

## Versions

- **A**: every lamp is tested
- **B** `duckstation-297`: lamps that give less than 1% of the unshadowed sum are left out. Not if the sum may not be too small for good.
- **C** `bevy-020`: lamps below 1% are tested with the chance strength / limit; if so, they count as if they had the strength of the limit. Not if the result may not scatter, or must be repeatable.
- **D** `bevy-020`: the same with a limit of 10%. Not if the result may not scatter, or must be repeatable.
- **E** `bevy-020` + `embree-012`: as D, but a first loop without branches moves the chosen lamps to the front, a second one tests them. Not if the result may not scatter, or must be repeatable.

## Go straight to

- size: 8 lamps: **D** (`bevy-020`). Gain over A 1.23-2.7x, B 1.16-1.46x, C 1.26-1.56x, E 0.86-1.00x. Slower than E in "8 lights over 2 powers of ten, cheap tests: ns per point" (compiled for plain x86-64).
  - If the result may not scatter, or must be repeatable: **B** (`duckstation-297`). Gain over A 1.06-2.1x.
    - If the sum may not be too small for good: **A**.
- size: 64 lamps: **E** (`bevy-020` + `embree-012`). Gain over A 4.9-7.2x, B 1.72-2.8x, C 2.5-4.1x, D 1.02-1.40x.
  - If the result may not scatter, or must be repeatable: **B** (`duckstation-297`). Gain over A 1.87-3.9x.
    - If the sum may not be too small for good: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `one-of-many-lights-by-importance` if one light is chosen for each point.
- B was too dark by 0.5 to 13% of the sum. C, D and E lose nothing on average; the scatter of a single point is 0.004 to 0.03 of the sum for C, 0.08 to 0.32 for D and E. Average over many points or pictures.
- To leave out all lamps below 10% is no way out: with 64 lamps whose strengths span 2 powers of ten nothing at all was left.
- To test a random quarter of all lamps gave a scatter of 0.43 to 1.6, more than D and E in every case, with 64 lamps also with more tests.
- Both limits are assumed. A test took about 27 or 280 ns; E is ahead of D only with the cheap ones.
- Not exactly the same result: within the loss or the scatter that the notes give.
