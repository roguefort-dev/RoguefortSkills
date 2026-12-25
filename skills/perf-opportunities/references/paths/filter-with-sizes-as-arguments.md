# Filter with sizes as arguments

Problem: One compute kernel for all filters gets window, stride, spacing and padding as arguments, although a layer never changes them.

Search words: specialization constant, push constant, conv2d

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: all sizes arrive as arguments at run time
- **B** `highway-063`: a kernel for each layer, with the sizes as numbers in its text
- **C** `highway-063` + `filament-103`: one text for all layers; the sizes are constants that the driver puts in when it builds the pipeline
- **D** `highway-063` + `filament-103`: the same, and a constant of zero means that the size comes as an argument
- **E** `highway-063` + `fftw-020`: a kernel for each layer with all loops over the window written out

## Go straight to

- size: any: **B** (`highway-063`). Gain over A 1.29-1.58x, C 0.99x, D 1.00x, E 0.91-1.00x.

## Notes

- Every shape needs a pipeline of its own in B, C and E. Build them before the first use.
