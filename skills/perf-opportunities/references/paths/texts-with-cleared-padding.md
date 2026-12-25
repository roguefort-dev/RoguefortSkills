# Texts with cleared padding

Problem: Write texts one after the other so that each one begins at a multiple of 8 bytes, with zeros in the gap.

Search words: alignment, memcpy, page boundary, over-read, zero fill

## Versions

- **A**: the zeros are written byte by byte behind the text
- **B**: the zeros are written by one call that fills memory
- **C**: all the room is cleared first, then the texts are written
- **D** `v8-089`: the last 8 bytes of the room are cleared first, then the text is written over them
- **E** `h2o-077`: the text is written, then the last 8 bytes are loaded, masked and stored
- **F**: the last word is loaded from the text, masked and stored; the rest is copied as whole words. Not if up to 7 bytes behind a text must not be read.

## Go straight to

- size: 13 or 16 bytes in every text: **D** (`v8-089`). Gain over A 1.00-1.40x, B 1.72-2.7x, C 1.81-2.1x, E 1.13-2.6x, F 1.27-1.76x.
- size: 0 to 40 bytes, mixed: **F**. Gain over A 1.96-2.1x, B 2.3-2.4x, C 1.57-1.66x, D 1.14-1.22x, E 1.21-1.32x.
  - If up to 7 bytes behind a text must not be read: **D** (`v8-089`). Gain over A 1.69-1.71x, B 1.98-2.0x, C 1.36-1.38x, E 1.06-1.09x.
- size: 200 to 3,000 bytes: **A**. Gain over B 1.04-1.05x, C 1.29-1.34x, D 0.94-0.96x, E 0.94-0.95x, F 0.95-0.96x.
- Anything else: **D** (`v8-089`), the best over all measured cases without special needs. Gain over A 1.00-1.71x.

## Notes

- For long texts the versions differ by less than two runs of the same version can.
- For an empty text D, E and F must not touch the 8 bytes before the room.
