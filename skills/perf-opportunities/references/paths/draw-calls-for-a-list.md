# Draw calls for a list

Problem: Send a list of items to draw with few calls.

Search words: batching, instancing, draw call, index buffer, render state

## Versions

- **A**: one call for each item
- **B** `duckstation-001`: the items keep their order, here from near to far; neighbours with the same state go into one call
- **C** `melonds-109`: items are ordered by their state first, then equal neighbours go into one call. Not if the picture depends on the order of the draws, as with blending.

## Go straight to

- size: any; use: the number of calls counts (fewest calls): **C** (`melonds-109`). Gain over A 1.13-20000x, B 1.13-16012x.
  - If the picture depends on the order of the draws, as with blending: **B** (`duckstation-001`). Gain over A 1.00-20x.

## Notes

- See the path `draw-list-in-groups` for the fastest way to make the groups.
- Drawing in state order loses the order from near to far, which lets the depth test skip hidden pixels.
- Not exactly the same result: within the order of drawing.
