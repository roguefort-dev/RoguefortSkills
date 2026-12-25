# Tiles or direct drawing

Problem: Choose for every pass of a frame between a mode with a fixed cost and cheap pixels (tiles) and one without the fixed cost and with dear pixels (direct), before the number of pixels is known.

Search words: heuristic, previous frame, render pass, least-loaded

## Versions

- **A**: tiles if the pass has more than a fixed number of draw calls
- **B** `mesa-142`: the device counts the pixels of each pass; the mean of the last four frames decides for the same pass
- **C** `mesa-142`: the same, but only the count of the last frame decides
- **D** `mesa-142` + `nginx-012`: one moving average of the counts for each pass; a new count goes in with a weight of 0.05
- **E** `mesa-142` + `nginx-012`: the same with a weight of 0.3
- **F**: tiles always
- **G**: direct always

## Go straight to

- use: a pass covers about as many pixels as in the frame before, or the number changes slowly (fewest units): **B** (`mesa-142`). Gain over A 1.43-1.63x, C 1.00x, D 1.00x, E 1.00x, F 1.34-1.59x, G 2.5-3.5x.
- use: mostly steady, but the whole scene changes at once now and then (measured with a cut every 50 frames) (fewest units): **C** (`mesa-142`). Gain over A 1.49x, B 1.01x, D 1.14x, E 1.02x, F 1.45x, G 2.7x.
- use: every frame shows something new, so that the last count says nothing (fewest units): **F**. Gain over A 1.02x, B 1.20x, C 1.44x, D 1.01x, E 1.14x, G 1.80x.

## Notes

- Nothing was timed: this is a counted model. Assumed: 100,000 units for the tiles of a pass, 0.1 unit for a pixel in tiles and 1 unit for a pixel drawn directly. Put in the costs of your device.
- The count must not depend on the mode that was chosen, or the choice flips back and forth.
- Which fixed mode is best without a useful history depends on how large the passes are. Here most passes were large enough for tiles.
- A pass that is new, or whose target was made anew, has no history: begin with the fixed rule.
