# Steps through a volume with empty space

Problem: Find how much light passes a box of densities along a ray; a large part of the box is empty.

Search words: delta tracking, ray march, majorant, dda, transmittance

## Versions

- **A**: every step of the ray reads the density
- **B** `mesen2-048`: a byte for each block of 8 x 8 x 8 cells says if it is empty; asked at each step
- **C**: at an empty block the ray goes straight to where it leaves the block
- **D** `cycles-010`: occupied blocks joined to boxes; the ray gets all its entries and exits first, sorted, and steps only between them
- **E**: every step, an exponential at each, end when no light is left. Not exact.
- **F** `astcenc-050`: every step, exponents added, one exponential for 8 steps to see if light is left. Not exact.
- **G**: steps 4 times longer. Not exact.
- **H** `filament-107`: steps 4 times longer, the first at a random place for each ray. Not exact.
- **I**: random events: distance to the next one drawn from the largest density of the whole box. Not exact.
- **J** `cycles-011`: the same with the largest density of each block; empty blocks are crossed without a read. Not exact.

## Go straight to

- use: mean over many rays, the time until its scatter is small counts: **H** (`filament-107`). Gain over A 2.4-3.8x, I 2.7-110x, J 2.6-283x.
  - If the result must be exact: **A**.
- use: number of rays is fixed, density is cheap to read; shape: about 2% of the blocks filled: **D** (`cycles-010`). Gain over A 8.8-23x, B 3.5-5.5x, C 2.3-2.7x, E 13-21x, F 9.3-19x, G 2.5-9.6x, H 2.5-9.1x, I 2.4-7.0x, J 1.22-1.61x.
- use: number of rays is fixed, density is cheap to read; shape: about 15% of the blocks filled: **J** (`cycles-011`). Gain over A 5.1-11x, B 3.0-3.7x, C 2.3-2.8x, D 2.3-3.7x, E 7.9-14x, F 5.6-12x, G 1.48-4.8x, H 1.48-4.3x, I 1.53-3.5x.
  - If the result must be exact: **C**. Gain over A 2.2-4.2x, B 1.19-1.46x, D 0.98-1.33x.
- use: number of rays is fixed, density is cheap to read; shape: more than half of the blocks filled: **J** (`cycles-011`). Gain over A 3.5-4.9x, B 3.4-4.3x, C 3.3-4.5x, D 4.3-5.7x, E 5.3-6.1x, F 3.8-5.2x, G 0.99-2.0x, H 0.99-2.0x, I 1.03-1.44x.
  - If the result must be exact: **A**. Gain over B 0.84-1.01x, C 0.89-0.96x, D 1.12-1.23x. Slower than B in "256 cells each way, 60% filled, 828 boxes: ns per ray" (compiled for plain x86-64), C in "256 cells each way, 60% filled, 828 boxes: ns per ray" (compiled for plain x86-64).
- use: number of rays is fixed, a density costs about 100 ns or more: **J** (`cycles-011`). Gain over A 15-100x, C 3.0-15x, D 2.2-15x, H 4.8-29x, I 2.3-17x.
  - If the result must be exact: **D** (`cycles-010`). Gain over A 1.16-39x, C 0.96-1.36x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `light-made-and-lost-along-a-ray` if the medium fills the way of the ray, and the exponentials are what costs.
- See the path `light-made-along-a-ray` if the medium itself makes light that is added up.
- One ray of J or I is a rough guess: with a fixed number of rays the picture gets far noisier. H has much less scatter for each ray.
- A block counts as occupied if a cell next to it is: the mixing of 8 corners reads one cell further.
- Boxes and largest densities must be made again when the volume changes.
- C, D and J divide by the direction of the ray: put a tiny value in the place of a 0 along an axis, else 0 times infinity gives NaN.
- Not exactly the same result: within the noise of random steps: A to D add the same steps and differ by rounding; E and F also call a ray dark below 1/10,000 of the light; G has a fixed error of its own; H, I and J are random, their mean over many rays is right or nearly so.
