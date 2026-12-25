# Uneven rectangle into tiles

Problem: A rectangle of a picture in rows is copied into a tiled picture, and its edges need not lie on whole tiles; the colours are changed on the way.

Search words: swizzle, morton, texture, detile, blit

## Versions

- **A**: the fast routine for whole tiles only if all edges are even, else the place of each pixel is worked out
- **B** `blake3-034` + `pffft-026`: all colours are changed into a second buffer as large as the picture; the whole tiles inside go to a fast routine that fills one cache line after the other, the strips at the edges pixel by pixel. Takes more memory.
- **C** `pcsx2-031`: the place of each pixel is the sum of an entry for x and an entry for y from two tables
- **D** `blake3-034`: the whole tiles inside go to the fast routine, which goes row by row; only the four strips at the edges pixel by pixel
- **E** `blake3-034` + `pffft-026`: the same, the fast routine fills one cache line after the other
- **F** `blake3-034` + `pffft-026`: the same, and only pixels outside whole pieces of 4 x 4 are handled one by one

## Go straight to

- size: about 10 x 10 pixels; shape: uneven edges: **C** (`pcsx2-031`). Gain over A 1.47-1.56x, B 1.55-1.64x, D 1.46-1.58x, E 1.46-1.57x, F 1.07-1.13x.
- size: 100 x 60 pixels or more; shape: uneven edges: **F** (`blake3-034` + `pffft-026`). Gain over A 4.4-7.3x, B 1.77-3.7x, C 2.9-4.6x, D 1.55-4.3x, E 1.47-4.2x.
- size: any; shape: whole tiles: **A**. Gain over B 1.25-2.2x, C 3.0-8.1x, D 0.96-1.08x, E 0.91-1.12x, F 0.85-1.27x. Slower than F in "2048 x 1024, whole tiles: ns per pixel" (compiled for plain x86-64).
- Anything else: **F** (`blake3-034` + `pffft-026`), the best over all measured cases without special needs. Gain over A 0.79-7.3x. Slower than A in "608 x 384, whole tiles: ns per pixel" (compiled for plain x86-64).
