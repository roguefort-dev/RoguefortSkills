# Light through many thin layers

Problem: Find how much light passes along a line through a tree of thin layers that each let a part of it through.

Search words: transparent, shadow, transmittance, any hit, bvh

## Versions

- **A**: the nearest layer is searched, its part is multiplied, and the search starts again from the root behind it
- **B** `cycles-002`: one search collects all layers on the line, which are then sorted by distance and multiplied
- **C** `cycles-002`: one search collects all layers; they are multiplied in the order in which they were found
- **D** `haproxy-003`: one search that goes on: nodes and layers wait in a heap ordered by distance
- **E** `speexdsp-006` + `cycles-002`: one search; each layer has two stored end values that are mixed instead of its costly function. Not exact.

## Go straight to

- size: any: **C** (`cycles-002`). Gain over A 1.48-16x, B 0.99-1.06x, D 1.53-2.5x, E 0.75-1.07x. Slower than E in "3000 layers, 15 on a line, 0% opaque (ns)" (compiled for plain x86-64).

## Notes

- The list of B and C has a fixed length; a line with more layers must count as dark in all versions, or go on with a second search.
- C is only correct if the order of the layers does not matter, so not for layers that also add light.
- Not exactly the same result: within rounding errors.
