# Maximum of square windows

Problem: Each output of a kernel is the maximum of a square window of an image, and the windows lie side by side.

Search words: max pooling, downsample, subgroupmax

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one lane for each output goes over its whole window
- **B** `ggmlvk-060`: a subgroup of 64 lanes shares one window and ends with subgroupMax
- **C** `ggmlvk-060`: the same with a subgroup of 32 lanes
- **D** `ncnnvk-031`: 256 lanes share one window; each subgroup of 64 writes its maximum into one shared slot, and one lane takes the largest slot
- **E**: a first dispatch takes maxima of 8 by 8, a second one the maxima of these, with one lane for each output
- **F** `ggmlvk-060`: the same first dispatch; in the second one a subgroup of 64 shares each output

## Go straight to

- size: windows of 3 x 3 to 8 x 8: **A**. Gain over B 2.1-7.5x, C 2.1-7.0x.
- size: windows of 32 x 32: **B** (`ggmlvk-060`). Gain over A 1.58-3.8x, C 1.00-1.32x, D 1.00-1.03x, E 1.05-1.21x, F 1.06-1.29x.
- size: windows of 256 x 256: **F** (`ggmlvk-060`). Gain over A 5.9-58x, B 0.96-4.2x, C 7.7x, D 0.94-1.06x, E 1.03-1.32x.
- Anything else: **B** (`ggmlvk-060`), the best over all measured cases without special needs. Gain over A 0.13-14x. Slower than A in "1024x1024 windows of 3x3".

## Notes

- See the path `few-outputs-from-long-sums` if sums of long rows are needed.
- The fewer outputs there are, the more A leaves the device idle: it has only one lane for each.
- Sums or means can be made in the same ways, but then floats are added in another order.
