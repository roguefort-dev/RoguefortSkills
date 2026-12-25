# Walk with clamped ends

Problem: Walk through a table of 256 colours with a constant step, and limit the place to the table for each pixel of a row.

Search words: gradient, fixed point, scanline, palette

## Versions

- **A**: each place is limited to 0 and 255, then the colour is read
- **B** `dav1d-025`: the first and the last pixel inside the table are worked out; three loops, the outer two as in A, the middle one without limits
- **C** `dav1d-025`: the same three parts, but the outer two are filled with the first or the last colour
- **D** `highway-029`: one test for 8 pixels: if all lie in the table, they are read without limits, else as in A

## Go straight to

- size: rows of 16 pixels: **A**. Gain over B 1.65-3.4x, C 1.54-2.9x, D 1.57-3.1x.
- size: rows of 200 to 4,000 pixels: **C** (`dav1d-025`). Gain over A 0.97-6.3x, B 1.00-6.5x, D 1.28-19x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- C gains most where much of the row lies outside the table: up to 6.3 times if the ramp covers 5% of a row of 4,000 pixels, 1.1 times if the ramp is longer than the row.
- If the ramp is as long as a row of 200 pixels or longer, A and C take the same time within 11%.
- It works only if the place moves by the same step for each pixel. Steps below zero and a step of zero need the same results as A: test them.
