# Pick from two images by mask

Problem: A mask chooses between two pictures that must be computed first; the output takes each pixel from one of them.

Search words: blend, compositing, layer, bounding box, tile

## Versions

- **A**: both pictures are computed for a whole tile, then a loop picks for each pixel
- **B** `libvips-016`: a loop looks whether all mask values of the tile are equal and leaves at the first other one; if they are, only one picture is computed
- **C** `libvips-016` + `brotli-022`: the same test, but it reads the whole mask of the tile without leaving early
- **D** `libvips-016`: the test and the choice are made for each line of the tile
- **E**: a branch for each pixel, which computes only the pixel that is needed

## Go straight to

- size: any: **D** (`libvips-016`). Gain over A 1.24-2.0x, B 1.15-1.47x, C 1.00-1.36x, E 2.0-5.4x.

## Notes

- The masks here are areas with straight borders, so most lines are uniform even in a mixed tile. With a mask that changes from pixel to pixel the test finds nothing.
- Works only if a line of a picture can be computed without the rest of the tile.
