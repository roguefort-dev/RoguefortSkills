# Pixels in interleaved order to rows

Problem: Write a picture out row by row that is stored with the bits of x and y interleaved.

Search words: morton, z-order, swizzle, tile, texture

## Versions

- **A**: the place of each pixel is made from x and y, bit by bit
- **B** `pcsx2-031`: two tables for each pair of sizes, one for x and one for y; the place is the sum of two entries
- **C** `flycast-115`: one table for all sizes; the rest of the place comes from shifts and masks
- **D** `snes9x-144`: a table for each byte of x and y; the entries are joined with OR
- **E**: no table: the place is counted up inside the mask of the x bits (subtract the mask, then AND with it)
- **F** `ppsspp-186`: one instruction deposits the bits of x, one those of y. Needs BMI2.

## Go straight to

- size: any: **F** (`ppsspp-186`). Gain over A 7.0-23x, B 0.99-1.36x, C 1.07-1.48x, D 1.51-2.2x, E 0.98-1.46x.
  - On a processor without BMI2: **B** (`pcsx2-031`). Gain over A 7.1-18x, C 1.07-1.20x, D 1.51-1.69x, E 0.98-1.09x.

## Notes

- See the path `uneven-rectangle-into-tiles` if a rectangle with any edges goes into a picture made of tiles.
- See the path `bits-in-another-fixed-order` if single words are changed and not rows of places.
- Sides are powers of two.
- Some processors carry out the deposit instruction in many small steps (AMD before Zen 3), and F is slow there. Ask for the model, not only for the instruction.
- B needs two tables for each pair of sides that occurs.
