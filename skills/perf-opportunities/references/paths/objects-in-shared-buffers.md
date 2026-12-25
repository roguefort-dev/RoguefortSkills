# Objects in shared buffers

Problem: Draw many objects of different size with as few changes of the bound buffer as possible.

Search words: suballocation, vertex buffer, slab, alignment

## Versions

- **A**: a buffer for each object
- **B** `bevy-104`: shared buffers of 1 MB, in which each object has a range; larger objects get a buffer of their own
- **C** `bevy-104`: shared buffers of 16 MB
- **D** `bevy-104`: shared buffers of 256 MB

## Go straight to

- order: the objects are drawn in any order (fewest changes): **D** (`bevy-104`). Gain over A 1000-20000x, B 814-19830x, C 1.00-17170x.
- order: the objects are drawn sorted by buffer (fewest changes): **D** (`bevy-104`). Gain over A 1000-20000x, B 6.0-110x, C 1.00-7.0x.
- use: the memory held counts (fewest MB): **A**. Gain over B 0.99-1.05x, C 1.01-1.40x, D 1.15-1.40x.

## Notes

- See the path `growing-a-shared-buffer` if objects are added while the buffer is in use.
- These are counted changes and not times.
- All objects fit into one buffer of D here. If yours need several, draw them sorted by buffer. A device can also limit the size of a buffer.
