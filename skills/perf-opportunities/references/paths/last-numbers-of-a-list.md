# Last numbers of a list

Problem: A kernel computes o[i] = 3 * a[i] + b[i] for lists whose length is no multiple of four, while the device loads vectors of four faster.

Search words: tail, remainder, vec4, padding

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each lane loads and stores single numbers
- **B**: a kernel copies both lists into buffers of vectors, then the work runs on these
- **C**: vectors of four for all full ones, and a small dispatch of its own for the last numbers
- **D**: vectors of four; the lane behind the last full one sees by a test that it has the rest, and does it number by number through a second binding of the same buffers
- **E** `ffmpeg-180`: vectors of four over the end; the buffers are rounded up to full vectors, and nobody reads what is written there. Not if the buffers have no room behind the last number.

## Go straight to

- size: a few hundred thousand numbers, which the cache holds: **D**. Gain over A 1.92x, B 2.6x, C 1.02x, E 1.00x.
- size: tens of millions of numbers, beyond the cache: **A**. Gain over B 2.4x, C 1.02x, D 1.00x, E 1.00x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.00-1.92x.

## Notes

- See the path `list-packed-before-its-upload` if the host fills the buffers.
- See the path `vector-loop-tail` if the processor does the work.
- See the path `products-with-a-tile-past-the-end` if the work is a matrix product in tiles.
