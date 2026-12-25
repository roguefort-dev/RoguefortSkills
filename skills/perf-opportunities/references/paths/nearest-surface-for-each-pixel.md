# Nearest surface for each pixel

Problem: Several threads write points with a depth and a number into one picture; the nearest point of each pixel stays.

Search words: compare-and-swap, z-buffer, depth test

## Versions

- **A**: a lock for each group of 16 pixels guards depth and number
- **B**: a flag for each pixel serves as its lock
- **C** `bevy-149` + `ffx-008`: depth in the upper and number in the lower half of a 64-bit word, one atomic maximum for each point
- **D** `jolt-065` + `bevy-149`: the same word, but it is read first and written only if the point is nearer
- **E** `duckdb-137`: a picture for each thread, joined at the end. Takes more memory.
- **F**: a plain comparison without atomics; for one thread only

## Go straight to

- threads: 1: **F**. Gain over A 2.3-6.5x, B 1.53-4.4x, C 1.10-3.4x, D 1.04-1.18x, E 0.90-1.00x.
- threads: 4; shape: about 8 points for each pixel: **E** (`duckdb-137`). Gain over A 2.0-4.2x, B 1.60-2.8x, C 1.04-5.5x, D 0.68-2.4x. Slower than D in "512 x 512, 8 points a pixel, near ones first, 4 threads" (compiled with AVX-512).
  - If memory is tight: **D** (`jolt-065` + `bevy-149`). Gain over A 1.09-3.2x, B 0.68-2.6x, C 0.50-4.5x. Slower than B in "512 x 512, 8 points a pixel, any order, 4 threads" (compiled with AVX-512), C in "512 x 512, 8 points a pixel, any order, 4 threads" (compiled with AVX-512).
- threads: 4; shape: hundreds of points for each pixel: **E** (`duckdb-137`). Gain over A 9.9-47x, B 3.7-17x, C 1.75-9.4x, D 1.13-1.66x.
  - If memory is tight: **D** (`jolt-065` + `bevy-149`). Gain over A 7.7-38x, B 2.8-11x, C 1.34-6.5x.
- Anything else: **D** (`jolt-065` + `bevy-149`), the best over all measured cases without special needs. Gain over A 1.09-38x.

## Notes

- The picture for each thread (`duckdb-137`) also has to be cleared and joined; both are in the times.
- The nearest point must have the largest number in the upper half: turn the depth round if near points have small ones, or take the minimum.
