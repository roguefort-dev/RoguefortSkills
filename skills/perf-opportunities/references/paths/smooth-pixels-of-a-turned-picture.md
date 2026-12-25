# Smooth pixels of a turned picture

Problem: Turn a grey picture by any angle; each new pixel is mixed from 4 x 4 old ones around its place, with cubic weights.

Search words: bicubic, warp, affine, remap, rotation

## Versions

- **A**: for each pixel the place, the eight weights and the mixture are worked out
- **B** `opencv-066`: the places of 64 pixels are worked out first and stored; then weights and mixture pixel by pixel
- **C** `opencv-066`: the places and the weights of 64 pixels are worked out first and stored, then the mixtures
- **D** `melonds-108`: the place is rounded to 1/32 pixel, and a table holds four weights for each of the 32 fractions. Not exact.
- **E** `melonds-108`: the same, with a table of all 16 products as whole numbers for each of the 32 x 32 pairs of fractions (32 KB). Not exact.
- **F** `opencv-066` + `melonds-108`: the places of 64 pixels first, then the mixtures with the table of 16 products. Not exact.

## Go straight to

- rate: most new pixels lie inside the old picture: **F** (`opencv-066` + `melonds-108`). Gain over A 1.76-4.9x, B 1.38-3.3x, C 1.32-2.8x, D 1.52-4.1x, E 1.32-1.84x.
  - If the result must be exact: **C** (`opencv-066`). Gain over A 1.29-1.76x, B 1.01-1.18x.
- rate: most new pixels lie outside the old picture and get a fixed value: **F** (`opencv-066` + `melonds-108`). Gain over A 1.42-3.2x, B 1.21-2.2x, C 1.78-2.5x, D 1.37-3.0x, E 1.21-1.78x.
  - If the result must be exact: **B** (`opencv-066`). Gain over A 1.18-1.45x, C 1.11-1.47x.
- Anything else: **C** (`opencv-066`), the best over all measured cases without special needs. Gain over A 0.80-1.76x. Slower than A in "640 x 480 pixels, half as large" (compiled for plain x86-64).

## Notes

- See the path `rotate-image-by-90-degrees` if the angle is a quarter turn: then pixels are only moved.
- See the path `picture-at-another-size` if the picture is only scaled.
- The old picture had 640 x 480 bytes. For a picture that does not fit into the cache nothing was timed.
- Correct the whole weights of each set so that they add up to the same total, else flat areas change.
- Rounding the place changed a pixel by 0.02 to 0.05 steps on average.
- Not exactly the same result: within one step of brightness: D, E and F round the place to 1/32 pixel; at the edge of the picture a whole pixel can be there in one version and missing in the other.
