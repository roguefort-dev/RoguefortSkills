# Frame of a box

Problem: Draw the outline of a box with square corners in one solid colour.

Search words: stroke, rectangle, rasterizer

## Versions

- **A**: each pixel of the picture is tested against the outer and the inner box
- **B** `melonds-018`: the same tests, but only for the pixels of the outer box
- **C**: the outline is turned into a list of edges and filled by a filler for any shape
- **D** `snes9x-128`: a list of the spans of each row is made first, then painted
- **E** `skia-009`: four filled bars; one bar if the line is so thick that no hole is left

## Go straight to

- size: any: **E** (`skia-009`). Gain over A 6.7-385x, B 1.97-146x, C 2.6-7.6x, D 1.02-1.96x.

## Notes

- All versions cut the box to the picture. The four bars must not overlap if the colour is mixed with what is below.
