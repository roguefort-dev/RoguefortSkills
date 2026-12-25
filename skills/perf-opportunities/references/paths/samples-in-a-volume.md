# Samples in a volume

Problem: Eight rays walk through a grid of densities; at each step every ray mixes the eight corners of its cell.

Search words: trilinear, soa, ray march

## Versions

- **A**: one ray after the other, one load for each corner
- **B**: eight rays in a vector, one gather for each corner. Needs AVX2.
- **C** `ispc-047`: two neighbouring corners of a ray come with one load of 8 bytes; shuffles sort them into left and right. Needs AVX2.
- **D** `box2d-046`: all eight corners of a ray are loaded into one vector; the eight vectors are then transposed. Needs AVX2.
- **E** `ispc-048`: a test whether all rays are in the same cell: if so, one load for each corner, copied to all lanes, else gathers; the test is given up after its first failure. Needs AVX2.
- **F** `ispc-048`: the same, but the test is made at each step. Needs AVX2.
- **G** `ispc-048` + `ispc-047`: test until it fails, else the loads of C. Needs AVX2.
- **H** `ispc-048` + `ispc-047`: test at each step, else the loads of C. Needs AVX2.

## Go straight to

- hits: the eight rays are in the same cell at most steps: **F** (`ispc-048`). Gain over A 5.0-23x, B 3.4-4.1x, C 1.82-2.2x, D 2.5-2.9x, E 1.18-1.39x, G 1.08-1.27x, H 0.97-1.12x.
  - On a processor without AVX2: **A**.
- hits: the eight rays are in different cells: **C** (`ispc-047`). Gain over A 2.9-11x, B 1.68-1.92x, D 1.15-1.45x, E 1.71-1.92x, F 1.71-1.93x, G 0.98-1.04x, H 0.98-1.05x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If both happen, take H: its test costs next to nothing when it fails.
- No version tests the position: rays must stay inside the grid, with one cell to spare at the far sides.
- B to H work out places in 32 bits: a grid with more than 2 billion values needs wider ones.
