# Segments that cross

Problem: Find all pairs of line segments that cross or touch.

Search words: sweep line, bounding box, grid, computational geometry

## Versions

- **A**: each segment is tested against all others
- **B** `duckdb-013`: the segments are sorted by their upper end; a list holds those that are still open, and each new one is tested against the list
- **C** `duckdb-013`: the same from 16 segments on, below that all pairs
- **D** `duckdb-013`: sorted by their upper end; for each segment the inner loop stops at the first one that starts below its lower end
- **E**: a grid with cells of 64 x 64 units. Not if the size of the area is unknown or the coordinates have no limit.
- **F** `skia-011`: a grid of at most 32 x 32 cells, whatever the size of the area. Not if the size of the area is unknown or the coordinates have no limit.

## Go straight to

- size: 8 segments: A to D differ by little here, and the plain test of all pairs is good enough.
  - Compiled for plain x86-64: **D** (`duckdb-013`). Gain over A 1.11x, B 1.15x, C 1.09x, E 1.63x, F 1.62x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.13x, C 0.99x, D 0.93x, E 1.49x, F 1.51x.
- size: 60 to 1,500 segments; shape: short ones, or long ones that stand upright: **F** (`skia-011`). Gain over A 2.8-70x, B 1.29-3.9x, C 1.30-4.0x, D 1.09-4.1x, E 0.91-225x.
  - If the size of the area is unknown or the coordinates have no limit: **D** (`duckdb-013`). Gain over A 2.6-17x, B 0.93-1.54x, C 0.98-1.54x.
- size: 600 segments; shape: long ones in all directions: **D** (`duckdb-013`). Gain over A 1.72-1.76x, B 1.09-1.10x, C 1.09-1.10x, E 23-24x, F 8.6-8.8x.
- Anything else: **D** (`duckdb-013`), the best over all measured cases without special needs. Gain over A 1.07-17x.

## Notes

- See the path `items-that-cross-each-row` if the crossings with rows are wanted, not those between the segments.
- The coordinates were whole numbers and the test is exact in 64 bits. With floats a test close to zero can go either way.
- A segment that lies in several cells meets the same partner more than once: report the pair in only one of them.
- Upright segments are long in the direction of sorting, so B to D can skip little there. If most segments stand upright, sort by the left end instead.
- The differences of the coordinates are taken in 32 bits, so the coordinates must stay below about 2^30.
- Not exactly the same result: within the order of the pairs.
