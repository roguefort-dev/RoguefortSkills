# All smaller levels of an image

Problem: Make all smaller levels of a picture (1/2, 1/4, 1/8 ...).

Search words: mipmap, downsample, box filter

## Versions

- **A**: each level is made from the full picture
- **B**: each level is made from the whole level above it
- **C** `libvips-002`: the picture is read once from top to bottom; as soon as a level has two finished rows, they are joined into one row of the next level

## Go straight to

- size: any: **C** (`libvips-002`). Gain over A 6.1-22x, B 1.01-1.28x.

## Notes

- See the path `picture-at-half-its-size` for the step from the full picture to the first level.
- See the path `sums-of-parts-split-by-halving` if a row of numbers is halved and exact sums are wanted.
- The levels are the same only if they hold sums or enough bits: a level made from a rounded level carries its rounding on.
- The width and the height were multiples of the smallest scale. Else a last row or column without a partner needs a rule of its own, and the versions may differ there.
