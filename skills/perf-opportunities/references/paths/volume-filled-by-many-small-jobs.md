# Volume filled by many small jobs

Problem: Run a small job for each place of a volume with width, height and depth.

Search words: loop collapse, tile, wavefront, grid, parallel for

## Versions

- **A**: the depth runs in the innermost loop
- **B** `liquiddsp-069`: one slice after the other: the width in the innermost loop, the depth in the outermost
- **C** `fftw-005`: the longest side of the block is halved again and again until a block is small, then plain loops
- **D** `mesa-170`: a test before the loops: one slice after the other if the job writes a volume, the depth innermost if it reads along the depth

## Go straight to

- use: the job writes its place of a volume that is stored slice by slice: **D** (`mesa-170`). Gain over A 4.4-64x, B 1.00x, C 1.20-9.2x.
- use: the job reads along the depth and adds to a total for its width and height; size: what it reads from fits the cache (4 MB): **A**. Gain over B 0.98-2.0x, C 0.90-1.72x, D 0.99-1.01x.
- use: the job reads along the depth and adds to a total for its width and height; size: what it reads from is far larger than the cache (256 MB): **C** (`fftw-005`). Gain over A 1.08-3.9x, B 1.04-2.8x, D 1.12-3.9x.
- Anything else: **D** (`mesa-170`), the best over all measured cases without special needs. Gain over A 0.94-64x.

## Notes

- No job may need the result of another one.
- For writes B and D are the same code, for reads A and D.
- For the reads each place of the picture depended only on the width and the height, so all jobs of one column read the same number.
- D is for a program with both kinds of jobs; if all of them write, B does the same without the test.
