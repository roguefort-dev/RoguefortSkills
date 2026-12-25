# Read a list backwards

Problem: Copy a list in reverse order.

Search words: permute, reverse copy

## Versions

- **A**: one item after the other, from the last to the first
- **B**: the reversed iterator of the library in a plain loop, which the compiler can turn into vectors
- **C** `ffmpeg-167`: 32 bytes are loaded forwards, turned round in the register, and stored. Needs AVX2.
- **D** `ffmpeg-158`: 32 bytes are loaded, turned round inside each half, and the halves are stored in exchanged order. Needs AVX2.
- **E** `cmsisdsp-032`: a gather instruction with falling offsets loads 8 numbers. Needs AVX2.

## Go straight to

- size: any: **C** (`ffmpeg-167`). Gain over A 2.9-13x, B 0.82-3.2x, D 0.98-1.35x, E 4.0-4.5x. Slower than B in "reverse 4099 floats: ns per item" (compiled with AVX-512).
  - On a processor without AVX2: **B**. Gain over A 2.2-4.2x.

## Notes

- See the path `product-with-a-list-read-backwards` if the reversed numbers are only multiplied.
- Input and output must not overlap.
