# Passes of a pyramid on a device

Problem: Build a pyramid with the lowest value of each area on a graphics device, where each pass ends with a barrier.

Search words: single pass downsampler, bilinear, mipmap, compute shader

## Versions

- **A**: a pass for each level; three cells instead of two are read where a size is odd
- **B** `filament-108`: stretched to a power of two, a pass for each level. Takes more memory.
- **C** `filament-108` + `ffx-035`: stretched to a power of two; one group builds many levels of its tile in shared memory. Takes more memory.
- **D** `filament-108`: padded to a multiple of 64, a pass for each level
- **E** `filament-108` + `ffx-035`: padded to a multiple of 64; one group builds many levels of its tile in shared memory

## Go straight to

- size: any (fewest passes): **E** (`filament-108` + `ffx-035`). Gain over A 4.0-5.0x, B 4.5-5.5x, C 1.00x, D 4.0-5.0x.

## Notes

- See the path `lowest-value-of-any-area` if the processor builds the pyramid.
- The passes are counted, not timed.
- With padding, places in the picture must be converted with the padded size, not with the size of the picture.
- Not exactly the same result: within how far a value lies below the true lowest one; it is never above it.
