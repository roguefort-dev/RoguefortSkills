# Largest items of a device list for the host

Problem: The host needs the few largest of millions of floats that a graphics processor has in its memory.

Search words: top-k, readback, bus transfer, quickselect

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A** `tantivy-010`: the whole list is copied to the host, where values above a limit go into a buffer of 2K that is cut to K when full
- **B** `ggmlvk-006`: the device sorts blocks of 1,024 and keeps the best of each, until one block is left; only K items are copied to the host
- **C** `tantivy-010`: the host searches its own copy of the list with the buffer of 2K, and the device does nothing. Not if the host has no copy of the list.

## Go straight to

- size: any: **C** (`tantivy-010`). Gain over A 3.8x, B 2.5x.
  - If the host has no copy of the list: **B** (`ggmlvk-006`). Gain over A 1.54x.

## Notes

- See the path `largest-items-of-a-list-on-a-device` for faster ways on the device: B used one of the slower ones.
- See the path `best-n-of-many-values` for other ways on the processor.
- Timed with 4 million random floats and K = 40.
- Not exactly the same result: within the order of the items.
