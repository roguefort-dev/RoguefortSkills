# Picture at half its size

Problem: Make a picture of half the width and height, where each new pixel is the average of four.

Search words: bilinear, mipmap, downsample, box filter

## Versions

- **A**: a general function samples the picture at a real position between four pixels, with four weights
- **B** `filament-029`: the four pixels are averaged with real numbers
- **C** `filament-029`: the four pixels are added as whole numbers, 2 is added and the sum shifted down by 2

## Go straight to

- size: any: **C** (`filament-029`). Gain over A 7.1-90x, B 2.9-20x.

## Notes

- See the path `all-smaller-levels-of-an-image` if more levels are needed.
- See the path `picture-at-another-size` if the factor is another one.
- This holds for a factor of exactly 2 and an even width and height; other positions need the weights.
