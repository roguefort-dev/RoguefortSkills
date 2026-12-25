# Convolution 3x3 with many channels

Problem: A compute kernel applies a convolution with a 3x3 window to a picture with many input and output channels.

Search words: winograd, im2col, conv2d

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one pass copies every window into a column of a matrix, then follows a matrix product
- **B** `ncnnvk-041`: only the matrix product, which computes the address of each item in the picture itself
- **C**: loops over the window and the input channels, straight from the picture
- **D** `ggmlvk-062`: each group copies its tile and the border around it into shared memory, then loops over the windows
- **E** `ncnnvk-003` + `ncnnvk-042`: blocks of 2x2 results: transform, product for each frequency, transform back; the edge is treated in load and store
- **F** `ncnnvk-003` + `ncnnvk-042`: the same with blocks of 4x4 results
- **G** `ncnnvk-003`: blocks of 4x4, with passes of their own that pad the picture and crop the result
- **H** `ncnnvk-003` + `ncnnvk-042`: the same as F with blocks of 6x6 results

## Go straight to

- shape: about 8 channels: **D** (`ggmlvk-062`). Gain over A 5.8x, B 1.09x, C 1.09x, E 1.58x, F 1.06x, G 1.42x, H 1.59x.
- shape: 32 channels or more: **H** (`ncnnvk-003` + `ncnnvk-042`). Gain over A 4.0-4.1x, B 3.6-3.8x, C 3.5-3.9x, D 3.4-4.1x, E 1.86-1.97x, F 1.07-1.12x, G 1.16-1.23x.
- Anything else: **F** (`ncnnvk-003` + `ncnnvk-042`), the best over all measured cases without special needs. Gain over A 3.5-5.4x.

## Notes

- See the path `channels-mixed-at-each-pixel` if the window is a single pixel.
- See the path `filter-window-in-a-picture` if the picture has a single channel.
- Not exactly the same result: within rounding, which is larger for E to H.
