# Tone curve on small integers

Problem: Apply a curve that is slow to compute, with powers and cases, to every pixel of a picture with 8, 12 or 16 bits.

Search words: interpolation, tone mapping, gamma, transfer function

## Versions

- **A**: the curve is computed for each pixel
- **B** `dav1d-019` + `ffmpeg-070`: a table with the result for each possible value is made once and kept. Not if the curve is new for each picture.
- **C** `dav1d-019` + `ffmpeg-070`: the same table is made anew for each picture
- **D** `libvips-033`: a table of 257 points, and a straight line between two of them. Not exact.
- **E** `dav1d-019`: the table is made at the first use; each pixel asks whether it is ready. Not if the curve is new for each picture.
- **F** `dav1d-019` + `duckdb-096`: the table is made at the first use; the question is asked once before the loop. Not if the curve is new for each picture.

## Go straight to

- size: a picture with four times as many pixels as the pixel type has values, or more: **B** (`dav1d-019` + `ffmpeg-070`). Gain over A 21-27x, C 1.00-8.4x, D 6.6-8.9x, E 1.56x, F 0.99-1.00x.
  - If the curve is new for each picture: **C** (`dav1d-019` + `ffmpeg-070`). Gain over A 3.0-27x, D 1.00-8.7x.
- size: a picture with fewer pixels than the pixel type has values, or as many: **B** (`dav1d-019` + `ffmpeg-070`). Gain over A 20-24x, C 26-6329x, D 6.6-8.0x, E 1.56-1.65x, F 0.99-1.11x.
  - If the curve is new for each picture: **D** (`libvips-033`). Gain over A 2.9-3.2x, C 3.5-921x.
    - If the result must be exact: **A**. Gain over C 1.20-301x.
- Anything else: **C** (`dav1d-019` + `ffmpeg-070`), the best over all measured cases without special needs. Gain over A 0.00-27x. Slower than A in "16 bits, 256 pixels" (compiled with AVX-512).

## Notes

- See the path `power-curve-on-floats` if the pixels are floats.
- See the path `weights-from-average-differences` if the values are sums that are divided by one number first.
- B and F run the same loop. A and D read no table of full size: D was off by up to 2 steps with 8 and 12 bits, and by up to 28 of 65,536 with 16 bits.
- E and F were measured with 16 bits only.
- If only some values can occur, as with 12 bits in a 16-bit pixel, make the table only that long.
- Limit the value before the look-up if a pixel can lie outside of the table, as with 12 bits kept in 16.
- Lanes for the curve itself were not measured. A curve without powers can be faster that way than any table.
- D is wrong wherever the curve jumps between two of its points. Take a full table for a curve with steps.
