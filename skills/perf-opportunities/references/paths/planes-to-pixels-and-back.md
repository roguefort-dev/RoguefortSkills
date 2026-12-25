# Planes to pixels and back

Problem: Join four planes of samples, bytes or floats, into packed pixels.

Search words: interleave, rgba, unpack, planar, swizzle

## Versions

- **A**: for each pixel the four samples are copied one by one
- **B**: the same loop, written so that the compiler can use vectors: slices of one known length, no other work inside
- **C**: for each plane a pass over the whole output that fills every fourth place
- **D** `volk-037`: 16 bytes of each plane are zipped in two steps
- **E** `volk-037`: 32 bytes of each plane are zipped in two steps, then the halves are put in order. Needs AVX2.

## Go straight to

- shape: floats: **D** (`volk-037`). Gain over A 1.67-3.8x, B 0.81-1.22x, C 2.6-5.7x, E 0.88-1.34x. Slower than B in "join four planes of floats, rows of 1920, out of cache: ns per pixel" (compiled with AVX-512), E in "join four planes of floats, rows of 30: ns per pixel" (compiled with AVX-512).
- shape: bytes, rows of more than a hundred pixels: **E** (`volk-037`). Gain over A 15-17x, B 1.96-17x, C 29-32x, D 1.42-1.55x.
  - On a processor without AVX2: **D** (`volk-037`). Gain over A 11x, B 11x, C 21x.
- shape: bytes, rows of about 30 pixels, too short for a group of 32: **D** (`volk-037`). Gain over A 1.39-1.53x, B 1.40-1.54x, C 2.3-2.6x, E 1.50-1.95x.
- Anything else: **D** (`volk-037`), the best over all measured cases without special needs. Gain over A 1.39-11x.

## Notes

- See the path `packed-pixels-split-into-planes` for the way back.
- Whether B becomes vectors depends on the compiler; with bytes it did not in a build for plain x86-64.
- A was kept from becoming vectors on purpose. A plain loop in your program may already be B; look at the machine code.
- The pixels behind the last whole group were copied one by one. In rows of 30 bytes E has no whole group at all; a last group that overlaps the one before would help there, which was not timed.
