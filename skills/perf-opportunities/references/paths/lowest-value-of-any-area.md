# Lowest value of any area

Problem: Build a pyramid with the lowest value of each area from a picture whose sizes are not powers of two.

Search words: hi-z, occlusion, mipmap, depth, downsample

## Versions

- **A**: each level is half as large; three cells instead of two are read where a size is odd
- **B** `filament-108`: the picture is stretched to a power of two first, then every level halves exactly. Takes more memory.
- **C** `filament-108` + `ffx-035`: stretched to a power of two, then many levels for one tile before the next tile. Takes more memory.
- **D** `filament-108`: the picture is padded to a multiple of 64, then every level halves exactly
- **E** `filament-108` + `ffx-035`: padded to a multiple of 64, then many levels for one tile before the next tile

## Go straight to

- size: about 300 x 200 pixels, with odd sizes at several levels: **D** (`filament-108`). Gain over A 1.23-1.55x, B 13x, C 14x, E 1.63-1.76x.
- size: 1 to 2 million pixels: **A**. Gain over B 6.1-13x, C 6.7-15x, D 0.90-1.20x, E 1.45-1.76x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `passes-of-a-pyramid-on-a-device` if a graphics device builds the pyramid.
- These times are from a processor, where tiles bring nothing.
- With padding, places in the picture must be converted with the padded size, not with the size of the picture.
- NaN must not occur: the comparison can drop it or keep it.
- Not exactly the same result: within how far a value lies below the true lowest one; it is never above it.
