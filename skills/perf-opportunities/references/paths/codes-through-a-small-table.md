# Codes through a small table

Problem: A compute kernel turns codes of 4 bits into values with a table of 16 entries.

Search words: lookup table, lut, codebook, dequantize

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the table lies in a storage buffer
- **B** `ffmpeg-253`: the table lies in a uniform buffer
- **C**: the table is a constant array in the text of the kernel
- **D** `ffmpeg-253`: each group copies the constant array into shared memory and reads it there
- **E** `ffmpeg-253`: each group copies the table from the storage buffer into shared memory and reads it there
- **F** `fmt-021`: entries of 2 bits: the table is one 32-bit number, read with shift and mask
- **G** `fmt-021`: entries of more bits: the table is a few 32-bit numbers, chosen by the upper bits of the code
- **H** `fmt-021`: entries of 4 bits: the table is one 64-bit number

## Go straight to

- size: any: **A**. Gain over B 1.00-1.77x, C 0.99-1.35x, D 0.92-1.11x, E 0.92-1.11x, F 0.91-1.48x, G 1.09-1.24x, H 1.86x.

## Notes

- Where a lane makes only a few look-ups, E or F took slightly less time than A.
