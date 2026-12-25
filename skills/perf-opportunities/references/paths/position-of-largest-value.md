# Position of largest value

Problem: Find the largest number of a list and the place of its first occurrence.

Search words: argmax, horizontal

## Versions

- **A**: one by one: a larger value replaces the best one and its place
- **B** `cmsisdsp-012`: four values for each step, the place is a base plus a constant
- **C** `opus-031`: the first value is taken before the loop, and the replacement is marked as rare
- **D**: two passes: the largest value first, then a search for its place
- **E** `cmsisdsp-030`: the best value and its place in each lane of a vector
- **F** `highway-074`: the best value and the number of its block in each lane
- **G** `eigen-080`: blocks of 8 are compared with the best value; the best block is searched at the end
- **H** `eigen-080`: the same with blocks of 64
- **I** `eigen-080`: the same with blocks of 32

## Go straight to

- size: up to about 100 values; shape: 32-bit floats: **E** (`cmsisdsp-030`). Gain over A 2.9-4.4x, B 2.9-4.3x, C 1.72-2.6x, F 1.46-2.8x, G 0.63-3.3x, H 0.57-5.5x. Slower than G in "floats, falling, 64" (compiled for plain x86-64), H in "floats, falling, 64" (compiled for plain x86-64).
- size: up to about 100 values; shape: 16-bit numbers: **D**. Gain over A 1.07-5.3x, B 1.41-6.9x, C 0.79-3.1x, E 0.72-3.4x, F 0.80-3.7x, H 1.12-1.61x. Slower than C in "16-bit numbers, rising, 64" (compiled with AVX-512), E in "16-bit numbers, rising, 64" (compiled for plain x86-64), F in "16-bit numbers, rising, 64" (compiled with AVX-512).
- size: thousands of values or more; shape: 32-bit floats; order: random or falling: **H** (`eigen-080`). Gain over A 6.6-26x, B 6.6-26x, C 3.1-12x, E 0.83-2.4x, F 1.03-6.8x, G 0.82-1.56x. Slower than E in "floats, random, 1000" (compiled with AVX-512), G in "floats, random, 1000" (compiled with AVX-512).
- size: thousands of values or more; shape: 32-bit floats; order: rising, so that every block has a new largest value: **E** (`cmsisdsp-030`). Gain over A 5.3-11x, B 5.5-11x, C 2.4-4.3x, F 1.18-2.8x, G 3.7-5.0x, H 1.22-1.75x.
- size: thousands of values or more; shape: 16-bit numbers: **H** (`eigen-080`). Gain over A 1.46-11x, B 15-21x, C 4.8-7.8x, D 0.51-11x, E 0.99-4.1x, F 0.99-2.6x. Slower than D in "16-bit numbers, falling, 4096" (compiled with AVX-512).
- shape: 16-bit numbers with a sign, the largest size counts: **I** (`eigen-080`). Gain over A 1.24-6.4x, B 1.33-7.1x, C 1.24-7.8x.
- Anything else: **C** (`opus-031`), the best over all measured cases without special needs. Gain over A 0.22-2.6x. Slower than A in "16-bit numbers, rising, 4096" (compiled with AVX-512).

## Notes

- See the path `largest-size-without-its-place` if the place is not needed.
- See the path `largest-number-of-a-list` if only the value is wanted, or it must be moved to the end.
- Keep NaN out: the versions then give different places, and the search at the end (G, H, I) can run past the list.
