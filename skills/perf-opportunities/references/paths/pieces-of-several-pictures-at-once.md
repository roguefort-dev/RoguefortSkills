# Pieces of several pictures at once

Problem: Several pictures are in flight in a pool of threads; choose into how many pieces each one is cut.

Search words: parallel, pipeline, latency, frame threading

## Versions

- **A**: each picture is cut into 8 x 4 pieces
- **B** `svtav1-119`: 8 x 4 pieces, but only 4 bands as soon as at least half as many pictures are in flight as there are cores
- **C**: each picture is cut into 4 bands
- **D**: each picture is one piece
- **E** `dav1d-083`: as many pictures are opened as the root of the number of cores, and each is cut into as many bands. Not if the number of pictures in flight is fixed, because each one takes memory or must not wait longer.

## Go straight to

- threads: one picture in flight so far (fewest x): **E** (`dav1d-083`). Gain over A 0.93-2.2x, B 0.93-2.2x, C 1.07-8.3x, D 3.4-26x.
  - If the number of pictures in flight is fixed, because each one takes memory or must not wait longer: **A**. Gain over B 1.00x, C 0.91-3.9x, D 2.8-13x.
- threads: more than one picture in flight, but fewer than half as many as cores (fewest x): **A**. Gain over B 1.00x, C 0.98-3.7x, D 2.9-12x, E 0.82-1.27x. Slower than E in "64 pictures of 20 x 12 blocks, 32 cores, 2 in flight, start 2, cut 0: time against perfect sharing".
- threads: about half as many pictures in flight as cores (fewest x): **B** (`svtav1-119`). Gain over A 0.96-1.26x, C 1.00x, D 1.76-1.99x, E 1.10-1.24x.
- threads: at least as many pictures in flight as cores (fewest x): **D**. Gain over A 1.01-1.35x, B 1.01-1.10x, C 1.01-1.10x, E 1.15-1.35x.

## Notes

- See the path `pieces-for-a-pool-of-workers` if there is only one picture.
- Nothing was timed: the times come from a model of a schedule. Assumed, in units of the mean work of one block: 0.05 to 2 to start a piece, and 0.005 to 0.15 for each block along a cut.
- E opens 2 pictures on 4 cores, 4 on 16 and 6 on 32, whatever the case says, so it is not compared under equal terms: with one picture in flight before, each picture is then in flight two to three times as long as with A.
