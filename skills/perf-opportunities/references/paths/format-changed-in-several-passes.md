# Format changed in several passes

Problem: Kernels turn 32-bit floats that lie in planes, one for each channel, into 8-bit numbers with four channels side by side.

Search words: type conversion, planar, interleave, quantize

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a pass converts to 16-bit floats, a second one puts the channels side by side, a third one converts to 8 bits; barriers stand between them
- **B**: the first pass converts to 16-bit floats; one more pass puts the channels side by side and converts to 8 bits
- **C** `ffmpeg-278`: one pass loads a number from each plane, converts it and writes the four 8-bit numbers as one word

## Go straight to

- size: any: **C** (`ffmpeg-278`). Gain over A 2.6-3.8x, B 1.61-2.3x.

## Notes

- See the path `result-copied-to-its-place` if the last pass only moves numbers and changes no type.
- C still goes through 16-bit floats in the registers, as A does in memory. Without this step a number can be rounded in another way.
- If another kernel reads the 16-bit floats too, the first pass must stay.
