# Products with a tile past the end

Problem: A matrix product on a graphics processor computes 4 by 4 results for each lane, and the sides of the result need not be multiples of four.

Search words: bounds check, edge tile, zero padding, robust access

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each load is tested against the end, and gives zero behind it
- **B** `ffmpeg-269`: one test for each lane: a tile that lies inside runs a loop without tests, the others run the loop with tests
- **C** `ffmpeg-180`: the matrices have up to 3 rows or columns of zeros at the end; nothing is tested, and the result has room for full tiles too. Not if the matrices cannot get spare rows of zeros.
- **D** `ffmpeg-171`: the last tile is moved back until it ends at the edge, and stores only what the tile before it does not

## Go straight to

- shape: sides that are multiples of four: **B** (`ffmpeg-269`). Gain over A 2.2x, C 0.91x, D 1.00x.
- shape: sides that are no multiples of four: **C** (`ffmpeg-180`). Gain over A 2.7x, B 1.43x, D 1.11x.
  - If the matrices cannot get spare rows of zeros: **D** (`ffmpeg-171`). Gain over A 2.4x, B 1.29x.
- Anything else: **D** (`ffmpeg-171`), the best over all measured cases without special needs. Gain over A 2.2-2.4x.

## Notes

- See the path `last-numbers-of-a-list` if the kernel goes over a plain list.
- See the path `filter-with-borders-on-a-device` if the kernel is a filter that reads across the edge of a picture.
- See the path `matrix-product` for the product itself.
- D needs sides of at least four. The switch for robust buffer access in the driver changed nothing here.
