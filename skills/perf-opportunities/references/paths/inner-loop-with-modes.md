# Inner loop with modes

Problem: Draw spans of pixels when half a dozen mode flags decide what is done for each pixel, and the flags are the same for a whole span.

Search words: scanline, specialization, rasterizer

## Versions

- **A**: the flags are read from the state and tested for each pixel
- **B**: the flags are copied into a local variable before the loop, so the compiler may split the loop
- **C** `duckstation-068`: one simple loop over the span for each step, each behind one test
- **D** `pcsx2-001` + `dolphin-250`: one loop for each combination of flags, taken from a table when the span is drawn
- **E** `duckstation-281`: the same loops, but the pointer to the right one is stored with the span
- **F** `melonds-087`: one special loop for the combination that was seen first, the loop of B for all others

## Go straight to

- size: spans of about 4 pixels: **E** (`duckstation-281`). Gain over A 1.21-1.45x, B 1.20-1.37x, C 1.92-3.1x, D 0.92-1.06x, F 0.98-1.26x.
- size: spans of about 32 to 256 pixels: **E** (`duckstation-281`). Gain over A 1.69-5.7x, B 0.80-1.78x, C 1.32-3.2x, D 0.92-1.13x, F 0.84-1.77x. Slower than B in "spans of ~32, one mode, ns per pixel" (compiled with AVX-512), F in "spans of ~32, 64 modes at random, ns per pixel" (compiled with AVX-512).
- size: spans of thousands of pixels: **E** (`duckstation-281`). Gain over A 1.96-5.8x, B 1.18-2.6x, C 1.31-2.3x, D 1.00-1.34x, F 1.00-1.90x.
- Anything else: **E** (`duckstation-281`), the best over all measured cases without special needs. Gain over A 1.21-5.8x.

## Notes

- See the path `units-called-for-small-blocks` if many small units with a mode each are called one after the other.
- See the path `layers-switched-off-inside-windows` if rectangles switch layers on and off inside a row.
- The loops were built ahead by the compiler for all 64 combinations, as in `dolphin-250`. With more flags, make them at run time when a combination first appears, as in `pcsx2-001`; the time for that is not in the timings.
- E is right only if the flags of a stored span do not change after its pointer was chosen.
- In a build with wide vectors, B is faster than D only while the texture index does not wrap around inside the span. If it wraps, B takes much longer than D, also in short spans.
