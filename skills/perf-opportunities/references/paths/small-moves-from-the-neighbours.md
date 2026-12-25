# Small moves from the neighbours

Problem: Find where a block came from when it moved little or like the blocks beside it.

Search words: motion estimation, block matching, diamond search, predictor

## Versions

- **A**: every position in the window is compared in full
- **B** `ffmpeg-006`: the moves of the left and upper block are tried first, then small steps to the best neighbour place. Not exact.
- **C** `ffmpeg-006`: the same start, then steps in a hexagon. Not exact.
- **D** `ffmpeg-006` + `x264-002`: the hexagon, but each step tests only the places that the last one did not. Not exact.

## Go straight to

- hits: blocks do not move: **B** (`ffmpeg-006`). Gain over A 293-309x, C 2.8-3.1x, D 2.9-3.3x.
  - If the result must be exact: **A**.
- hits: blocks move by a few samples: **B** (`ffmpeg-006`). Gain over A 158-165x, C 1.98-2.0x, D 1.96-2.1x.
  - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `motion-of-blocks-between-pictures` if blocks move far, or the picture is noisy.
- Test the result: if the difference at the end is large, start a wider search for this block.
- Not exactly the same result: within the difference that is left: the walk stops at the first place that is better than all around it. For small moves that costs at most about one percent, for far moves or noise it can leave several times the difference.
