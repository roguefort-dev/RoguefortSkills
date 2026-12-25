# Wide text into a given buffer

Problem: Convert 16-bit text to UTF-8 into a buffer of given size, or say that it does not fit.

Search words: transcode, unicode, ascii, bounds check, encode

## Versions

- **A**: a first pass computes the exact length; if that fits, a second pass writes without tests
- **B** `ffmpeg-269`: if the buffer has room for three bytes for each unit, the first pass is left out; else as before
- **C** `simdutf-006`: as many units as surely fit are written without tests, again and again; the rest is written with a test for each character. Not if the buffer may not be changed when the text does not fit.
- **D**: the room is tested for every character; while the text is ASCII, 8 units are tested and written at once. Not if the buffer may not be changed when the text does not fit.
- **E**: one character after the other, each with a test of the room. Not if the buffer may not be changed when the text does not fit.

## Go straight to

- shape: ASCII, also with some emoji; size: 12 to 120 units; use: the text fits: **D**. Gain over A 1.17-2.7x, B 0.70-2.5x, C 1.02-2.5x, E 1.30-6.9x. Slower than B in "12 units ASCII with emoji, room for 3 a unit, ns per text" (compiled for plain x86-64).
  - If the buffer may not be changed when the text does not fit: **B** (`ffmpeg-269`). Gain over A 0.98-2.8x.
- shape: ASCII only; size: tens of thousands of units; use: the text fits: **C** (`simdutf-006`). Gain over A 1.56-1.78x, B 1.00-1.71x, D 0.96-1.31x, E 5.0-7.9x.
  - If the buffer may not be changed when the text does not fit: **B** (`ffmpeg-269`). Gain over A 1.00-1.63x.
- shape: ASCII with some emoji; size: tens of thousands of units; use: the text fits:
  - Compiled for plain x86-64: **B** (`ffmpeg-269`). Gain over A 1.03-1.14x, C 0.93-1.02x, D 0.93-1.03x, E 1.37-1.51x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 1.29-1.31x, B 1.23-1.30x, C 1.22-1.24x, D 1.21-1.23x.
    - If the buffer may not be changed when the text does not fit: **A**. Gain over B 0.95-0.99x.
- shape: Latin with many accents, Cyrillic or Chinese; use: the text fits: **E**. Gain over A 1.02-2.5x, B 0.90-2.3x, C 0.99-1.82x, D 0.83-1.98x. Slower than B in "12 units Latin with accents, room for 3 a unit, ns per text" (compiled for plain x86-64), D in "12 units Latin with accents, room for 3 a unit, ns per text" (compiled with AVX-512).
  - If the buffer may not be changed when the text does not fit: **B** (`ffmpeg-269`). Gain over A 0.99-2.5x.
- use: the text often does not fit: **A**. Gain over B 0.96-1.03x, C 0.67-38x, D 0.41-43x, E 0.64-38x. Slower than C in "12 units ASCII, one byte too little, ns per text" (compiled with AVX-512), D in "12 units ASCII, one byte too little, ns per text" (compiled with AVX-512), E in "12 units ASCII, one byte too little, ns per text" (compiled with AVX-512).
- Anything else: **B** (`ffmpeg-269`), the best over all measured cases without special needs. Gain over A 0.97-2.8x.

## Notes

- See the path `16-bit-text-to-utf-8-in-a-new-buffer` if you may choose the size of the buffer.
- See the path `output-with-a-known-bound` if the question is only how to test the room of an output.
- See the path `utf-8-to-utf-16-on-windows` if the way is from UTF-8 to 16-bit text.
- See the path `letters-that-a-narrow-code-lacks` if the target is a code of 7 bits that lacks most letters.
- Only for well-formed text: a half of a pair that stands alone is not handled.
- In the cases that do not fit a single byte was missing, so C to E wrote nearly the whole text in vain.
