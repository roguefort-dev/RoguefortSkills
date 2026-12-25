# Pixels inside a small triangle

Problem: Give every pixel inside a triangle a number; the edges are whole numbers, and the box around the triangle is known.

Search words: barycentric, edge function, texture filtering, bounding box

## Versions

- **A**: every pixel of the box is tested with two products for each edge
- **B**: every pixel of the box is tested, and the edge values are moved on by an addition
- **C** `ppsspp-239`: eight pixels are tested at once with vectors, moved on by additions, and written by a mask
- **D** `bevy-017`: for each row a division for each edge gives the first and the last pixel, and the row is filled
- **E** `bevy-017`: the same with one reciprocal for each edge and a correction
- **F**: the row ends of the row before are moved left and right until they fit

## Go straight to

- size: boxes up to 16 pixels wide: **C** (`ppsspp-239`). Gain over A 2.4-6.9x, B 1.26-3.6x, D 0.94-2.9x, E 2.3-5.6x, F 3.0-7.7x.
- size: boxes of about 64 pixels:
  - Compiled for plain x86-64: **D** (`bevy-017`). Gain over A 6.8-11x, B 3.9-5.7x, C 1.31-2.8x, E 3.7-4.0x, F 6.4-9.2x.
  - Compiled with AVX-512 allowed: **C** (`ppsspp-239`). Gain over A 9.9-13x, B 1.02x, D 1.05-2.4x, E 2.0-4.2x, F 3.7-6.1x.
- size: boxes of about 256 pixels: **D** (`bevy-017`). Gain over A 14-38x, B 1.22-18x, C 1.10-9.1x, E 2.9-3.8x, F 5.5-11x.
- Anything else: **D** (`bevy-017`), the best over all measured cases without special needs. Gain over A 1.12-38x.

## Notes

- See the path `pixels-of-a-square-inside-all-planes` if the question is a 4 x 4 square and the answer a mask.
- See the path `triangles-smaller-than-a-pixel` if many triangles cover no pixel or cannot be seen.
- See the path `triangles-with-a-depth-test` if each pixel also has a depth and its colour takes work.
- C writes whole groups of 8 pixels, so the row needs room up to the next multiple of 8, and no other thread may write there.
- Edge values must fit into 32 bits for the largest box.
- A test that sends boxes up to 4 pixels to A did not pay: A was slower than D there as well, and above that it is the same code.
- With AVX-512 the compiler turns the loop of B into vectors, and from 64 pixels on it is as fast as C.
