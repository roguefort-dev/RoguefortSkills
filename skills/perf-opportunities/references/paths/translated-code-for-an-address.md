# Translated code for an address

Problem: Find the translated code for an address of a simulated machine, or that there is none.

Search words: block cache, hash table, page table, emulation, two-level

## Versions

- **A**: a hash map with the default hash of the library
- **B** `ppsspp-284`: an array beside the simulated memory with one number for each instruction. Takes more memory.
- **C** `melonds-153`: an array with an entry of address and place for each 2 bytes; the memory area of the last jump is kept. Takes more memory.
- **D** `duckstation-130`: the upper 16 bits of the address pick a table, the lower ones the place in it; empty tables are one and the same. Takes more memory.
- **E**: a hash map with a cheap hash (one multiplication)
- **F**: a table of 1,024 places with address and block in front of that map

## Go straight to

- use: the program stays among a few dozen blocks for a while: **B** (`ppsspp-284`). Gain over A 4.0-6.1x, C 1.55-2.2x, D 1.20-1.91x, E 2.6-4.1x, F 1.13-1.77x.
  - If memory is tight: **F**. Gain over A 2.6-4.7x, E 1.74-3.2x.
- use: jumps to any block; size: about 500 blocks: **B** (`ppsspp-284`). Gain over A 2.8-3.2x, C 1.36-1.83x, D 1.05-1.17x, E 1.76-2.1x, F 1.20-1.79x.
  - If memory is tight: **F**. Gain over A 1.73-2.4x, E 1.19-1.51x.
- use: jumps to any block; size: about 20,000 blocks; hits: nearly all addresses have a block: **E**. Gain over A 1.31-1.37x, B 1.11-1.22x, C 1.33-1.69x, D 1.19-1.42x, F 0.98-1.06x.
- use: jumps to any block; size: about 20,000 blocks; hits: one address in five has none: **B** (`ppsspp-284`). Gain over A 1.79-1.89x, C 1.68-1.75x, D 1.35x, E 1.29-1.35x, F 1.31-1.40x.
  - If memory is tight: **E**. Gain over A 1.38-1.40x, F 0.97-1.08x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 1.23-4.7x.

## Notes

- See the path `few-addresses-that-have-a-handler` if nearly all addresses asked for have no entry.
- With 20,000 blocks at random the times of B, C and D differed by up to twice from run to run; those of the maps did not. Where nearly all addresses have a block, E was ahead of B in five of six runs, and B in the sixth.
- The arrays of B and C grow with the simulated memory (4 MB here), those of D with the parts of it that hold code.
- E and F have a cheap hash: a simulated program that chooses its addresses with care can make the map slow. The default hash of A resists that.
- All of them need the entry removed when the simulated code is overwritten.
