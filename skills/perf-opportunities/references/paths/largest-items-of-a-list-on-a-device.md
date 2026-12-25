# Largest items of a list on a device

Problem: Find the K largest floats of a long list, with their places, on a graphics processor.

Search words: top-k, radix select, bitonic sort, argmax

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the whole list is sorted, blocks of 1,024 in shared memory
- **B** `ggmlvk-006`: blocks of 256 are sorted in shared memory, the best K of each are kept, and the same goes on with these until one block is left
- **C** `ggmlvk-006`: the same with blocks of 1,024
- **D** `ggmlvk-006`: the same with blocks of 4,096
- **E** `ggmlvk-006` + `ggmlvk-007`: the same rounds with blocks of 1,024, but the limit of each block is found by counting digits of 4 bits, without a sort. Not if the K largest must stand in order.
- **F** `ggmlvk-006` + `ggmlvk-007`: the same with blocks of 2,048. Not if the K largest must stand in order.
- **G** `ggmlvk-007`: the limit of the whole list is found by counting digits of 8 bits in four passes, then one pass keeps what is larger. Not if the K largest must stand in order.
- **H** `ggmlvk-007`: the same, and the K that are kept are sorted at the end
- **I**: only for K = 1: rounds in which 64 lanes search the largest of 4,096 items

## Go straight to

- use: only the largest item, K = 1: **I**. Gain over B 15x, C 23x, D 43x, E 4.8x, F 6.3x, G 4.0x, H 4.4x.
- size: about 65,000 items; use: K of about 40: **E** (`ggmlvk-006` + `ggmlvk-007`). Gain over A 3.9x, B 1.52x, C 2.5x, D 7.5x, F 1.02x, G 3.0x, H 3.4x.
  - If the K largest must stand in order: **B** (`ggmlvk-006`). Gain over A 2.6x, C 1.68x, D 4.9x, H 2.2x.
- size: millions of items; order: random; use: K of about 40: **G** (`ggmlvk-007`). Gain over A 45x, B 4.7x, C 6.2x, E 1.46x. H was not timed here. In the other cases with millions of items and K above 1 it was the fastest one that gives an order.
  - If the K largest must stand in order: **B** (`ggmlvk-006`). Gain over A 9.7x, C 1.32x.
- size: millions of items; order: rising, or many equal values; use: K of about 40: **H** (`ggmlvk-007`). Gain over B 2.9-3.1x, C 3.8-4.1x, D 7.3-8.0x, E 1.00-2.4x, F 1.24-2.5x, G 0.94-0.95x.
- size: millions of items; use: K of about 1,000: **G** (`ggmlvk-007`). Gain over D 16x, F 6.1x, H 1.47x.
  - If the K largest must stand in order: **H** (`ggmlvk-007`). Gain over D 11x.

## Notes

- See the path `largest-items-of-a-device-list-for-the-host` if the host needs the result.
- See the path `best-n-of-many-values` if the processor does the work.
- A block must hold at least twice K items, or the rounds do not end.
- The floats are turned into whole numbers that sort in the same way. Leave out "not a number" first.
- Not exactly the same result: within the order: E to G leave the K largest unordered. Which of several equal values is kept can differ too.
