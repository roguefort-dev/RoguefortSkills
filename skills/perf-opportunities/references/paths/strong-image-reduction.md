# Strong image reduction

Problem: Reduce a picture to a quarter of its side or less with a good filter (Lanczos with three lobes).

Search words: box filter, reducing gap, resample, convolution

## Versions

- **A**: each new pixel is the sum over its whole window, and the weights are worked out each time
- **B** `ares-140`: the same, with the weights worked out once for each column and row
- **C** `ares-140` + `ffmpeg-015`: for each new line the lines of the window are added into one line first; then the filter runs along it
- **D** `ares-140` + `ffmpeg-015`: the filter runs along all lines first, and the whole result is kept; then down the columns
- **E** `ares-140` + `ffmpeg-015` + `dav1d-061`: the same, but only as many lines are kept as the window needs, in a ring
- **F** `melonds-108`: as C, with weights for 64 places between two pixels, of which the nearest is taken. Not exact.
- **G** `libvips-086`: whole blocks are averaged first until a factor of two to three is left; then as C. Not exact.

## Go straight to

- size: factors of 4 to 16: **G** (`libvips-086`). Gain over A 60-172x, B 12-60x, C 1.48-11x, D 2.6-10x, E 2.5-10x, F 1.32-12x.
  - If the result must be exact: **C** (`ares-140` + `ffmpeg-015`). Gain over A 11-51x, B 4.5-9.6x, D 0.97-1.80x, E 0.97-1.82x.

## Notes

- See the path `picture-at-another-size` if the new picture is larger, or not smaller than half.
- Thin lines and fine patterns can differ more in F and G than in the pictures of the test: look at your own.
- The border was added to the picture before; that time is not in the numbers.
- G needs a factor of 4 or more, else no whole block is left. If the sides are no multiple of the block, the columns and lines left over need care.
- Not exactly the same result: within a small difference: A to E differ by one step of brightness at most, F by one step and G by four steps in the pictures of the test.
