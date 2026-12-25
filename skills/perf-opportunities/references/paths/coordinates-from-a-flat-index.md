# Coordinates from a flat index

Problem: Each lane of a compute kernel gets the coordinates of its item in a tensor from a flat index, and the sides are known only at run time.

Search words: unravel index, modulo, division by invariant, permute

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: division and remainder by the sides, which arrive as arguments
- **B** `mgba-157`: high half of a product with a factor from the host, then an addition and a shift
- **C** `mgba-157`: the same, with the high half put together from products of 16-bit halves
- **D** `mimalloc-028`: high half of a product with a 64-bit reciprocal
- **E** `mgba-157`: only the high half of a product with a 32-bit reciprocal rounded up. Not if index times side can reach 2^32.
- **F** `highway-048`: a product with a float reciprocal, for indices below 2^24. Not if index times side can reach 2^32.
- **G** `highway-063`: the sides stand as numbers in the text of the kernel, which is built for one shape. Not if one kernel must serve all shapes.
- **H** `kfr-024`: the coordinates are computed for the first item of the lane, and each next one by adding one with a carry

## Go straight to

- use: each lane computes the coordinates of one item: **B** (`mgba-157`). Gain over A 1.47x, D 1.04x, E 1.00x, G 1.00x.
- use: each lane handles many items in a row (32): **A**. Gain over B 1.07-1.11x, C 1.13x, D 1.11x, E 1.06-1.11x, F 1.11x, G 0.95-1.01x, H 0.96-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `quotients-of-numbers-in-their-full-range` when the code runs on a processor and the numbers use all bits.
- See the path `divide-by-one-run-time-number` when the code runs on a processor.
