# Addresses in a buffer below 4 gib

Problem: A compute kernel reads items of a buffer through 64-bit addresses, and the buffer is smaller than 4 GiB.

Search words: pointer, buffer device address, 64-bit index

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: every index is widened to 64 bits, then multiplied by strides and item size
- **B**: the item number is computed in 32 bits, then widened and multiplied by the item size
- **C** `vkfft-025`: the whole byte offset is computed in 32 bits and widened only for the addition to the address
- **D**: the buffer is bound and read by index, without an address in the kernel. Not if the kernel gets only an address and no bound buffer.

## Go straight to

- order: items at scattered places: **D**. Gain over A 1.79x, B 1.64x, C 1.13x.
  - If the kernel gets only an address and no bound buffer: **C** (`vkfft-025`). Gain over A 1.57x, B 1.45x.
- order: the items of a column, one after the other: **A**. Gain over B 0.97-1.01x, C 1.00-1.02x, D 0.98-1.01x.
- Anything else: **C** (`vkfft-025`), the best over all measured cases without special needs. Gain over A 0.98-1.57x.

## Notes

- Let the host choose the kernel by the size of the buffer: with 4 GiB or more a 32-bit offset wraps around without a warning.
