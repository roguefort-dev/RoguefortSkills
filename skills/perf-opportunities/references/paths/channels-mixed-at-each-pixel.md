# Channels mixed at each pixel

Problem: A compute kernel makes each output channel of a pixel as a weighted sum of all input channels of that pixel.

Search words: 1x1 convolution, pointwise, nchw, matrix product

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the channels lie plane after plane; a lane computes one channel of one pixel
- **B**: the same planes, but a lane reads four neighbouring pixels as a vector
- **C** `cmsisdsp-007`: the same planes; a lane computes four pixels of four output channels, so each load of the picture serves four sums
- **D** `cmsisdsp-007`: four channels of a pixel lie side by side; a lane computes four channels of one pixel with weights in blocks of 4x4. Needs a storage order of its own.
- **E** `cmsisdsp-007`: the same layout; a lane computes four channels of four pixels. Needs a storage order of its own.
- **F** `cmsisdsp-007`: planes are first turned into groups of four channels, and the result is turned back

## Go straight to

- size: any: **C** (`cmsisdsp-007`). Gain over A 4.4-7.0x, B 3.4-3.8x, D 0.98-1.09x, E 0.99-1.48x, F 1.89-5.4x.

## Notes

- See the path `convolution-3x3-with-many-channels` if the window is 3x3.
- Not exactly the same result: within rounding.
