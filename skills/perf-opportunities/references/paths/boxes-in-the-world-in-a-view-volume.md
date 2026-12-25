# Boxes in the world in a view volume

Problem: Find the boxes that touch a view volume of six planes, when the boxes already stand in world space.

Search words: bounding box, frustum, aabb

## Versions

- **A**: the general test with a matrix, called with the identity
- **B** `bevy-066`: a version of the test without the matrix
- **C** `embree-007` + `bevy-066`: a ball around the box first, then the test without the matrix
- **D** `filament-036`: centres and half sizes in columns, all planes tested in lanes without an early exit. Needs a storage order of its own.
- **E** `bevy-019` + `embree-020`: a tree with 8 children for each node; the children are tested together and whole branches are left out. Not if the boxes move or change all the time. Needs a storage order of its own.

## Go straight to

- hits: few boxes are visible: **E** (`bevy-019` + `embree-020`). Gain over A 12-36x, B 11-20x, C 4.0-26x, D 1.36-3.7x.
  - If the boxes move or change all the time: **D** (`filament-036`). Gain over A 8.0-9.9x, B 3.7-7.9x, C 3.0-7.0x.
    - If the storage order is given: **C** (`embree-007` + `bevy-066`). Gain over A 1.43-3.0x, B 0.54-2.7x. Slower than B in "200000 boxes all round, in world space" (compiled with AVX-512).
- hits: half of the boxes or more are visible: **D** (`filament-036`). Gain over A 5.4-9.9x, B 2.3-5.0x, C 2.3-6.2x, E 0.74-1.27x. Slower than E in "200000 boxes in front, in world space" (compiled for plain x86-64).
  - If the storage order is given: **B** (`bevy-066`). Gain over A 1.57-2.7x, C 0.70-1.69x. Slower than C in "1000 boxes in front, in world space" (compiled with AVX-512).
- Anything else: **B** (`bevy-066`), the best over all measured cases without special needs. Gain over A 1.14-2.7x.

## Notes

- See the path `boxes-in-a-view-volume` if each box has a matrix.
