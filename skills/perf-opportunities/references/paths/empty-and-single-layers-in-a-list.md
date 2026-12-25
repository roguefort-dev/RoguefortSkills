# Empty and single layers in a list

Problem: Play back a recorded list of drawing commands with many layers that are empty or hold a single draw.

Search words: display list, opacity, save layer, overdraw, alpha

## Versions

- **A**: the list is played as it was recorded
- **B**: the start of a layer is only counted; the layer is made at the first draw in it
- **C** `flycast-119`: pairs of start and end with nothing between them are taken out of the list once, before it is played
- **D** `skia-081`: also, a layer around one opaque draw becomes that draw with the opacity of the layer

## Go straight to

- shape: many empty layers: **C** (`flycast-119`). Gain over A 1.44-1.59x, B 1.02-1.19x, D 1.00-1.43x.
- shape: many layers around one opaque draw: **D** (`skia-081`). Gain over A 1.76-2.5x, B 1.76-2.3x, C 1.82-2.6x.
- shape: layers around one soft draw, or nothing to remove: **A**. Gain over B 0.98-1.15x, C 0.93-1.09x, D 0.94-1.08x.
- Anything else: **D** (`skia-081`), the best over all measured cases without special needs. Gain over A 0.93-2.5x.

## Notes

- Fold a layer only around one opaque draw that lies inside the area of the layer.
- Take out an empty layer only if it is mixed in the usual way (over the picture). Some ways of mixing change the picture below also where the layer is empty.
- Not exactly the same result: within one step of an 8-bit colour for each layer that is folded into its draw (D).
