# Edges for many modes

Problem: Try many prediction modes for one block; each mode wants the edge samples of the block plain or smoothed with one of three strengths.

Search words: satd, rate-distortion, intra prediction

## Versions

- **A**: the edge is collected and smoothed again for each mode
- **B**: the edge is collected once and smoothed for each mode
- **C**: collected once; the last smoothed edge is kept with its strength
- **D** `x264-027`: collected once; each strength is smoothed when it is first needed and kept
- **E**: collected once, and all three strengths are smoothed before the loop
- **F** `x264-029`: smoothed samples are made one at a time when needed; the store holds value + 1, and 0 means "not made"

## Go straight to

- size: about 4 modes; hits: most modes want a smoothed edge: **C**. Gain over A 1.26-1.83x, B 1.01-1.53x, D 1.00-1.04x, E 1.01-1.42x, F 3.1-13x.
- size: 12 modes or more; hits: most modes want a smoothed edge: **D** (`x264-027`). Gain over A 1.64-3.2x, B 1.05-2.7x, C 0.96-1.95x, E 0.82-1.13x, F 3.8-15x. Slower than E in "8 x 8, 12 modes, any strength: ns per mode" (compiled for plain x86-64).
- hits: most modes want the plain edge: **C**. Gain over A 1.33-2.1x, B 0.99-1.07x, D 1.00-1.08x, E 1.01-1.88x, F 3.9-12x.
- Anything else: **D** (`x264-027`), the best over all measured cases without special needs. Gain over A 1.23-3.2x.

## Notes

- See the path `mode-for-each-block` if it is open which modes are tried at all.
- Kept edges are only right for one block and one size: forget them at the next block.
