# Sector of a gradient

Problem: For the gradient (two whole numbers) of each pixel, tell which of four directions it is nearest to: flat, steep or one of the two slants.

Search words: canny, edge direction, atan2, quantize, octant

## Versions

- **A**: the angle from the arc tangent of the library, then comparisons with 22.5 and 67.5 degrees
- **B** `astcenc-045`: a rough angle from one division and a short formula, then the same comparisons. Not exact.
- **C** `libvips-036`: a table of 256 KB, read with the upper 9 bits of both parts, gives the sector. Not exact.
- **D** `opencv-077`: no angle: the height is compared with the width times the slopes of the two borders, in 32 bits, with a test for each border
- **E** `opencv-077`: the same, but all comparisons are made and their results joined
- **F** `opencv-077`: the smaller size is compared with 0.4142 times the larger one, both in 16 bits; which of the two is larger tells flat from steep

## Go straight to

- size: any: **F** (`opencv-077`). Gain over A 95-461x, B 3.6-6.3x, C 2.9-12x, D 2.4-3.3x, E 2.5-2.8x.

## Notes

- See the path `direction-of-gradient-vectors` if an angle in 256 steps is wanted.
- See the path `angle-of-two-floats` if the angle itself is wanted.
- F shifts the sizes up by 5 bits, so parts may go up to 2,047. D and E hold up to about 27,000.
- All pairs of parts up to 980 were compared with A. By exact arithmetic D, E and F are right for all parts up to 1,392. From there to 2,047 two directions, less than a millionth beside a border, go to the wrong side.
- C sees steps of 4 only: with the small gradients of a real picture it is wrong most often.
- C as written takes parts of up to 1,023; larger ones are read as others.
- Not exactly the same result: within one sector: B puts 2 to 3 of 1,000 vectors into a neighbouring one, C 2 to 61 of 1,000 into a wrong one, which for parts of 3 and less can be flat instead of steep; D, E and F give what A gives.
