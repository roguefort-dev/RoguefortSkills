# Fractions to half floats

Problem: Turn 16-bit whole numbers p, which mean p / 65536, into 16-bit floats, cut off and not rounded.

Search words: half float, half precision, clz, conversion

## Versions

- **A**: a loop finds the leading bit, then the rest is shifted into place
- **B** `ffmpeg-118`: the leading bit is found with a bit scan instruction
- **C** `astcenc-038`: the number is converted to a 32-bit float, whose bits are shifted into place, one by one
- **D** `astcenc-038`: the same without branches, in a plain loop that the compiler vectorizes
- **E** `highway-056`: the number is put into the low bits of a large constant and the constant subtracted, then the bits are shifted, in a plain loop
- **F** `ffmpeg-070`: a table with the result for each of the 65,536 numbers
- **G** `ffmpeg-296`: 8 at a time with the instruction that converts floats to half floats (F16C). Needs AVX2.

## Go straight to

- size: any: **G** (`ffmpeg-296`). Gain over A 27-145x, B 1.09-19x, C 4.9-13x, D 0.88-2.5x, E 0.91-2.5x, F 2.7-6.8x. Slower than D in "small, 64 numbers: ns per number" (compiled with AVX-512).
  - On a processor without AVX2: **D** (`astcenc-038`). Gain over A 19-52x, B 4.7-7.9x, C 3.5-5.2x, E 1.04-1.40x, F 1.83-2.8x.

## Notes

- See the path `half-floats-to-and-from-wide-ones` if the numbers are floats of 16 bits.
- See the path `floats-narrowed-to-half-floats` if the numbers are 32-bit floats.
