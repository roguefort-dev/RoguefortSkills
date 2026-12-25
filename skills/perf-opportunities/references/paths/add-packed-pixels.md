# Add packed pixels

Problem: Add two images of 5-6-5 bit pixels, where each channel stops at its largest value.

Search words: rgb565, saturating, swar, blend

## Versions

- **A**: three channels are unpacked, added with a limit and packed again, in a loop that the compiler vectorizes
- **B** `snes9x-131`: a table over the sums of a channel holds the limited value
- **C** `dolphin-307`: red and blue are added in one word, a carry out of a field becomes a field of ones
- **D** `ffmpeg-109`: four pixels in a 64-bit word: added without the top bit of each field, then the carries are found

## Go straight to

- size: any: **A**. Gain over B 8.1-16x, C 2.3-2.6x, D 0.94-3.9x.

## Notes

- See the path `dim-packed-pixels` if one image is scaled and not two added.
- See the path `rounds-of-a-table-cipher` if the bytes of a word are replaced through a table and mixed.
