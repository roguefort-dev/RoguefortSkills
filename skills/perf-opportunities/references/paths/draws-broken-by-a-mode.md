# Draws broken by a mode

Problem: Draw rectangles in a fixed order, some with a picture and some without, in as few draw calls as possible.

Search words: texture, shader variant, quad

## Versions

- **A**: rectangles without a picture bind a white one, so each change ends the batch
- **B** `bevy-139`: the last picture stays bound, and a flag in the rectangle says that it is not used
- **C**: a white pixel is stored inside each picture, and rectangles without a picture read it
- **D** `skia-120`: up to eight pictures are bound for a batch, the white one among them; each rectangle holds the number of its picture
- **E** `skia-120` + `bevy-139`: eight pictures for a batch and the flag for rectangles without one

## Go straight to

- use: draw calls cost the most; shape: one picture (fewest calls): **B** (`bevy-139`). Gain over A 486-50040x, C 1.00x, D 1.00x, E 1.00x.
- use: draw calls cost the most; shape: a few pictures (up to about seven) (fewest calls): **D** (`skia-120`). Gain over A 39-77720x, B 22-50100x, C 22-50100x, E 1.00x.
- use: draw calls cost the most; shape: dozens of pictures (fewest calls): **E** (`skia-120` + `bevy-139`). Gain over A 11-13x, B 8.3-8.5x, C 8.3-8.5x, D 1.14-1.33x.
- use: only the time to make the batches counts: **A**. Gain over B 1.88-8.7x, C 1.12-9.1x, D 1.99-13x, E 1.90-15x.

## Notes

- The flag costs a test for each pixel; the white pixel inside each picture gives as few calls as `bevy-139` without it.
