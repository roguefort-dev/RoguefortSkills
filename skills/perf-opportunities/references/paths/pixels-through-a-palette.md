# Pixels through a palette

Problem: Draw pictures whose pixels are numbers in a palette of 5-bit colours that may change between pictures.

Search words: sprite, invalidation

## Versions

- **A**: the colour of each pixel is looked up and converted
- **B** `melonds-125`: the whole palette is converted once for each picture
- **C** `mgba-016`: a colour is converted when it is written into the palette; the picture only reads. Not if the palette is written at many places in the code.

## Go straight to

- size: at least four times as many pixels as colours in the palette: **B** (`melonds-125`). Gain over A 1.00-1.94x, C 0.93-1.75x.
- size: fewer pixels than colours in the palette; rate: the palette stays: **C** (`mgba-016`). Gain over A 1.20-1.57x, B 2.2-4.6x.
  - If the palette is written at many places in the code: **A**. Gain over B 1.85-3.0x.
- size: fewer pixels than colours in the palette; rate: many colours are written before each picture: **A**. Gain over B 1.26-2.8x, C 1.32-5.2x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `colours-of-five-bits-to-bytes` for the conversion of one colour, or if the pixels hold their colour themselves.
- A palette that changes within a picture, between two rows, must be converted again there (B); with C the rows see the change by themselves.
