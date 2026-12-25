# Pieces for a pool of workers

Problem: Cut one picture into pieces for a pool of threads so that it is done as early as possible.

Search words: tile, band, thread pool, load balance

## Versions

- **A**: the picture is cut as fine as allowed, 48 pieces at most
- **B**: a piece for each block
- **C** `kfr-049`: twice as many pieces as cores, or one for each 16 blocks if that is more, 48 at most
- **D** `ffmpeg-223`: one piece for each core
- **E** `ffmpeg-229`: 48 pieces at most, and the ones with the most work start first. Not if the cost of a piece cannot be estimated before it runs.
- **F** `kfr-049` + `ffmpeg-229`: as many pieces as in C, and the ones with the most work start first. Not if the cost of a piece cannot be estimated before it runs.

## Go straight to

- size: hundreds of blocks or more; use: a piece costs almost nothing to start and to cut (fewest x): **B**. Gain over A 0.95-1.57x, C 0.95-1.57x, D 1.19-2.2x, E 0.95-1.43x, F 0.95-1.43x.
- size: about 24 blocks; use: a piece costs almost nothing to start and to cut (fewest x): **E** (`ffmpeg-229`). Gain over A 1.00-1.20x, B 1.00-1.20x, C 1.00-1.40x, D 1.00-2.0x, F 1.00-1.11x.
  - If the cost of a piece cannot be estimated before it runs: **A**. Gain over B 1.00x, C 1.00-1.27x, D 1.00-1.69x.
- use: starting a piece costs about as much as a block of work, or a cut makes work twice (fewest x): **F** (`kfr-049` + `ffmpeg-229`). Gain over A 1.00-2.2x, B 0.83-3.0x, C 1.00-1.29x, D 0.96-1.79x, E 0.90-2.2x. Slower than B in "one picture of 20 x 12 blocks, 32 cores, start 0.05, cut 0.15: time against perfect sharing".
  - If the cost of a piece cannot be estimated before it runs: **C** (`kfr-049`). Gain over A 0.86-2.0x, B 0.74-3.0x, D 0.82-1.70x. Slower than A in "one picture of 6 x 4 blocks, 8 cores, start 0.05, cut 0.15: time against perfect sharing", B in "one picture of 20 x 12 blocks, 32 cores, start 0.05, cut 0.15: time against perfect sharing", D in "one picture of 6 x 4 blocks, 8 cores, start 2, cut 0.15: time against perfect sharing".

## Notes

- See the path `pieces-of-several-pictures-at-once` if several pictures are worked on at the same time.
- See the path `threads-for-the-stages-of-a-pipeline` if the work goes through several stages.
- See the path `uneven-shares-of-threads` if the work is a long list of items and not a picture with costs at each cut.
- See the path `pieces-of-work-on-several-threads` if the pieces are given and the question is whether threads pay.
- Nothing was timed: the times come from a model of a schedule. Assumed, in units of the mean work of one block: 0.05 to 2 to start a piece, and 0.005 to 0.15 for each block along a cut.
