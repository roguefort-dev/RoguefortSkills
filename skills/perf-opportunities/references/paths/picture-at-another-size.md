# Picture at another size

Problem: Scale a grey picture to another size; each new pixel is a mixture of the four old ones around its place.

Search words: bilinear, resample, zoom, resize

## Versions

- **A**: for each new pixel its place, both weights and the mixture are worked out
- **B**: what depends on the row is worked out once for each row, the rest for each pixel
- **C** `filament-022`: a table with the two places and the weight for each new column is made once for the picture
- **D** `filament-022`: with such a table all old rows are scaled along x and kept, then mixed two by two. Takes more memory.
- **E** `dav1d-061` + `filament-022`: the same, but only the last two scaled rows are kept, with their numbers
- **F** `snes9x-163`: a loop for this one factor: the constant weights 1/4 and 3/4 in 16 bits, no table

## Go straight to

- shape: exactly twice as wide and twice as high: **F** (`snes9x-163`). Gain over A 14-86x, B 12-75x, C 5.3-33x, D 1.54-9.0x, E 1.53-8.4x.
- shape: any other factor, between two thirds of the size and three times the size: **E** (`dav1d-061` + `filament-022`). Gain over A 3.4-18x, B 3.0-16x, C 1.21-6.9x, D 1.00-1.03x.
- Anything else: **E** (`dav1d-061` + `filament-022`), the best over all measured cases without special needs. Gain over A 3.4-18x.

## Notes

- See the path `strong-image-reduction` if the new picture has a quarter of the side or less: four pixels are too few there.
- See the path `picture-at-half-its-size` if the factor is exactly one half.
- See the path `picture-made-twice-as-large` if a new pixel is the plain mean of two neighbours.
- See the path `smooth-pixels-of-a-turned-picture` if the picture is turned, or if 4 x 4 pixels are mixed.
- F knows only the factor 2, with centres of pixels as places (weights 1/4 and 3/4). Test the factor in both directions, and compare the first and the last pixels with the general loop.
- The weights are whole numbers of 1/2048, so all versions give the same bytes. With both weights a value needs 30 bits, so 32-bit numbers are enough.
- On several threads each one needs its own two rows.
