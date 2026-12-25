# Pixel format chosen at run time

Problem: Convert many pixels to a format that is chosen while the program runs.

Search words: function pointer, specialization, pixel format

## Versions

- **A**: a call through a pointer for each pixel
- **B**: one loop; the format is read from the settings and tested for each pixel
- **C**: one loop; the format is an argument of the function
- **D** `snes9x-011`: one loop with the format built in when the program is compiled. Not if the format can change while the program runs.

## Go straight to

- size: any: **C**. Gain over A 2.6-21x, B 1.95-16x, D 0.83-1.20x. Slower than D in "8 pixels of a chosen format, ns per pixel" (compiled with AVX-512).

## Notes

- See the path `mode-known-by-the-caller` if the mode is tested once in each call and not for each element.
- The compiler moves the test out of the loop if it can see that the format stays the same; look at the machine code after a change.
- Read the format into a local variable before the loop. If it is read again for each pixel, the test stays in the loop, and the loop cannot use vector steps.
