# Items interpolated from a small grid

Problem: Compute each item from four entries of a small grid of bytes, with four weights of its own.

Search words: interpolation, pshufb, astc

## Versions

- **A**: item by item: index, value and weight are loaded, multiplied and added
- **B** `ffmpeg-071`: the tables of indexes and weights lie tap by tap, one plain loop for each tap
- **C** `ffmpeg-071`: the same order, values fetched with gather instructions. Needs AVX2.
- **D** `astcenc-071`: the grid lies in registers; a byte shuffle looks up four values for each item, a dot product of bytes adds them. Needs AVX2.
- **E** `pcsx2-193`: the grid lies in registers; 32 items at a time, tap by tap. Needs AVX2.
- **F** `dav1d-024` + `ffmpeg-284` + `astcenc-071`: a plain copy if every item has an entry of its own, else the byte shuffle with the dot product. Needs AVX2.
- **G** `ffmpeg-168`: one shuffle over 64 bytes and one dot-product instruction (VBMI and VNNI). Needs AVX-512.

## Go straight to

- shape: fewer entries than items, so that items are mixtures: **G** (`ffmpeg-168`). Gain over A 8.5-15x, B 9.8-18x, C 8.2-11x, D 1.07-1.99x, E 1.33-2.2x, F 1.09-1.99x.
  - On a processor without AVX-512: **D** (`astcenc-071`). Gain over A 7.7-11x, B 9.0-12x, C 5.7-7.8x, E 0.94-1.83x, F 1.00-1.09x.
    - On a processor without AVX2: **A**. Gain over B 1.16-1.29x.
- shape: one entry for each item: **F** (`dav1d-024` + `ffmpeg-284` + `astcenc-071`). Gain over A 14-15x, B 15-18x, C 12-13x, D 2.0-2.1x, E 2.4-3.0x, G 1.05-1.22x.
  - On a processor without AVX2: **A**. Gain over B 1.20x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The dot product of bytes fits only if values and weights do not overflow 16 bits in pairs and no weight is above 127. B and E add up in 16 bits as well, and D to G hold at most 64 entries.
