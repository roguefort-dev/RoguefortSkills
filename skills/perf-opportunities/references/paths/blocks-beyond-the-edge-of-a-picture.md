# Blocks beyond the edge of a picture

Problem: A compute kernel works on a picture in blocks of fixed size, and the sides of the picture need not be a multiple of the block.

Search words: padding, crop, tile, winograd

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one pass copies the picture into a larger one with zeros at the rim, and another pass cuts the result to size
- **B** `ncnnvk-042`: every load outside the picture gives zero, every store outside is left out
- **C** `ncnnvk-042` + `haproxy-088`: one test for each block: blocks that lie fully inside load and store without tests
- **D** `ncnnvk-042` + `ppsspp-016`: two dispatches: one without tests for the inner blocks, one with tests for the rim

## Go straight to

- size: any: **B** (`ncnnvk-042`). Gain over A 1.66-2.7x, C 0.92-1.09x, D 0.90-1.10x. Slower than D in "5117x5117".

## Notes

- See the path `filter-with-borders-on-a-device` if each pixel has a window of its own and the nearest pixel counts outside.
