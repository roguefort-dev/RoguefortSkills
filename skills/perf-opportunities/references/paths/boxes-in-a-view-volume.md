# Boxes in a view volume

Problem: Find the boxes that touch a view volume of six planes, when each box has a matrix that places it.

Search words: bounding box, transform, frustum culling, aabb

## Versions

- **A**: the turned box is tested exactly, plane by plane
- **B** `embree-007`: a ball around the box first, the exact test only if the ball touches
- **C** `filament-001`: an upright box around the turned one is made each time from the centre and the absolute matrix, then tested. Not if no invisible box may pass.
- **D** `filament-001` + `filament-036`: the upright box is kept in columns and tested against all planes in lanes, without an early exit. Not if no invisible box may pass. Needs a storage order of its own.

## Go straight to

- size: any: **D** (`filament-001` + `filament-036`). Gain over A 5.4-10x, B 5.6-9.1x, C 4.1-13x.
  - If no invisible box may pass: **A**. Gain over B 0.71-1.31x. Slower than B in "1000 boxes all round, a matrix each" (compiled with AVX-512).

## Notes

- See the path `boxes-in-the-world-in-a-view-volume` if the boxes have no matrix, or already stand in world space.
- The upright box has to be made again when an object moves.
- Not exactly the same result: within boxes near the edge: C and D let a few boxes through that lie outside, none is lost.
