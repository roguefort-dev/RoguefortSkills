# Polynomial fitted to each window

Problem: Smooth values by fitting a polynomial to each window by least squares and taking its value in the middle.

Search words: savitzky-golay, convolution, fir, symmetric, coefficient

## Versions

- **A**: the equations of the fit are solved for each window
- **B** `csound-098`: the fit gives fixed weights, worked out once; each output is a sum of products
- **C** `csound-098` + `ffmpeg-280`: the same, and the two values with the same weight are added first
- **D** `csound-098` + `cmsisdsp-021`: fixed weights, many outputs side by side, one weight after the other
- **E** `csound-098` + `ffmpeg-280` + `cmsisdsp-021`: both
- **F** `kfr-004`: sums over the window move on by the entering and the leaving value, and are made anew at regular places

## Go straight to

- size: any: **D** (`csound-098` + `cmsisdsp-021`). Gain over A 13-26x, B 3.3-8.3x, C 2.3-5.8x, E 0.91-0.96x, F 1.34-28x.

## Notes

- The cost of the moving sums (`kfr-004`) does not depend on the window: try them when the window is long.
- A NaN or infinite value spoils the moving sums until they are made anew.
- Not exactly the same result: within rounding.
