# Part of a packed picture

Problem: Unpack a window of a compressed picture whose blocks can only be read one after the other.

Search words: decode, seek, partial decode, jpeg, crop

## Versions

- **A**: the whole picture is unpacked, then the window is cut out
- **B**: the same, but unpacking stops after the last row of the window
- **C** `jpegturbo-013`: all codes up to the last row are read, but only the blocks of the window are transformed
- **D** `jpegturbo-013` + `mesen2-099`: the same, and the blocks are written straight into the result
- **E** `jpegturbo-013` + `mesen2-099` + `pcsx2-143`: an earlier pass kept the state of the reader for each row of blocks; reading starts at the row of the window. Not if the picture is read for the first time.

## Go straight to

- shape: a small window, about a hundredth of the picture: **E** (`jpegturbo-013` + `mesen2-099` + `pcsx2-143`). Gain over A 49-80x, B 9.7-74x, C 1.53-8.7x, D 1.58-9.1x.
  - If the picture is read for the first time: **C** (`jpegturbo-013`). Gain over A 7.6-42x, B 5.5-9.8x, D 0.98-1.09x.
- shape: a window of a quarter of the picture in the middle: **E** (`jpegturbo-013` + `mesen2-099` + `pcsx2-143`). Gain over A 3.5-3.7x, B 2.6-2.7x, C 1.08-1.15x, D 1.08-1.13x.
  - If the picture is read for the first time: **C** (`jpegturbo-013`). Gain over A 3.1-3.3x, B 2.3-2.5x, D 0.97-1.01x.
- shape: the whole picture: **A**. Gain over B 0.99-1.00x, C 0.99-1.00x, D 0.98-1.00x, E 0.98-1.02x.
- Anything else: **C** (`jpegturbo-013`), the best over all measured cases without special needs. Gain over A 1.00-42x.

## Notes

- The pass that keeps the states is not in the time. Do it while the picture is unpacked for another reason.
- Filters that look at neighbours need a border around the window.
- Measured with a made-up format after JPEG: blocks of 8 x 8 with codes of different length and a transform. In another format the codes that must be read can cost more or less of the whole.
