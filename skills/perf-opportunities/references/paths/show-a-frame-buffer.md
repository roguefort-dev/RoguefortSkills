# Show a frame buffer

Problem: Show the frame that an emulator or a decoder has made: 16-bit pixels in rows that are longer than the picture.

Search words: texture upload, pitch, row length, framebuffer

## Versions

- **A**: each frame is converted into a new image object
- **B** `snes9x-089`: each frame is converted into an image that is kept
- **C**: each frame is copied into a new image in the format of the frame. Not if the toolkit cannot draw this pixel format.
- **D** `snes9x-089`: each frame is copied into a kept image in the format of the frame. Not if the toolkit cannot draw this pixel format.
- **E** `snes9x-051`: an image object that points at the frame itself. Not if the toolkit cannot draw this pixel format. Not if the toolkit cannot take a row length, or the frame can change while it is drawn.

## Go straight to

- size: any: **E** (`snes9x-051`). Gain over A 17-40x, B 3.1-11x, C 8.7-9.8x, D 2.0-2.1x.
  - If the toolkit cannot draw this pixel format: **B** (`snes9x-089`). Gain over A 2.1-6.4x.

## Notes

- The kept image must be made again when the size of the picture changes, and not be written while it is still drawn.
- Memory for new images came from the system for each frame. How dear that is differed much between runs with small pictures.
