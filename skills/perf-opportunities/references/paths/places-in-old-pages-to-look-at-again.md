# Places in old pages to look at again

Problem: Every store into old memory is noted, so that a later pass visits each stored slot once.

Search words: remembered set, write barrier, card table

## Versions

- **A**: the address goes into a log of fixed size; when it is full, its entries become bits for each page
- **B** `sqlite-061`: the bit for the slot is set at once, in the bits of its page
- **C**: the address goes into a log that can grow; a slot that is there twice is skipped at the second visit. Not if the number of stores between two passes has no known limit. Not if a slot does not show whether its value has been visited already.
- **D**: the same log, sorted, and equal entries are taken out before the visits. Not if the number of stores between two passes has no known limit.
- **E**: a hash table holds each address once, and a list keeps the order. Not if the number of stores between two passes has no known limit.
- **F** `luajit-021`: each piece of 64 slots is noted once at its first store, and all of its slots are looked at in the pass. Not if a slot does not show whether its value has been visited already.
- **G** `pebble-041`: one bit for each slot of the whole memory, and a bit above for each word that is not zero

## Go straight to

- shape: stores go to neighbouring slots, such as a loop that fills an array:
  - Compiled for plain x86-64: **C**. Gain over A 2.2-2.5x, B 1.80-1.86x, D 6.2-8.3x, E 1.77-1.94x, F 1.10-1.14x, G 1.58-1.82x.
    - If the number of stores between two passes has no known limit: **F** (`luajit-021`). Gain over A 2.0-2.2x, B 1.63x, G 1.43-1.59x.
      - If a slot does not show whether its value has been visited already: **G** (`pebble-041`). Gain over A 1.38-1.42x, B 1.02-1.14x.
  - Compiled with AVX-512 allowed: **F** (`luajit-021`). Gain over A 2.6x, B 1.99x, C 1.20-1.24x, D 7.5-10x, E 2.0-2.4x, G 1.68-1.76x.
    - If a slot does not show whether its value has been visited already: **G** (`pebble-041`). Gain over A 1.46-1.52x, B 1.13-1.18x, D 4.2-6.1x, E 1.16-1.41x.
- size: a few thousand stores before each pass; shape: slots that are not neighbours: **C**. Gain over A 3.8-9.4x, B 3.6-8.9x, D 2.7-4.9x, E 0.90-2.7x, F 3.8-19x, G 0.95-2.2x. Slower than E in "2,000 stores, 400 slots again and again" (compiled for plain x86-64).
  - If the number of stores between two passes has no known limit: **G** (`pebble-041`). Gain over A 1.71-4.8x, B 1.67-4.5x, F 4.0-9.4x.
- size: about a hundred thousand stores before each pass; shape: slots anywhere, most are stored once: **C**. Gain over A 1.76-1.77x, B 1.41-1.42x, D 2.6x, E 1.43x, F 5.4-8.8x, G 1.27-1.28x.
  - If the number of stores between two passes has no known limit: **G** (`pebble-041`). Gain over A 1.37-1.40x, B 1.11x, F 4.3-6.9x.
- size: about a hundred thousand stores before each pass; hits: the same slots or a few pages again and again: **G** (`pebble-041`). Gain over A 1.44-2.0x, B 1.09-1.46x, C 1.16-2.8x, D 4.6-9.1x, E 0.78-4.5x, F 0.77-2.7x. Slower than E in "100,000 stores, 400 slots again and again" (compiled for plain x86-64), F in "100,000 stores, 400 slots again and again" (compiled for plain x86-64).
- Anything else: **G** (`pebble-041`), the best over all measured cases without special needs. Gain over A 1.37-4.8x.

## Notes

- See the path `objects-that-reach-into-the-next-page` if whole pages are marked as changed.
- See the path `flags-of-changed-parts` if it is enough to know which part of the heap has changed.
- See the path `stores-of-young-objects-into-old-ones` if the question is whether a store must be noted at all.
- The bits of G take 1/64 of the memory that they describe, always; the bits of B only for pages with a store.
- With several threads the bits must be set by an atomic operation, or each thread needs its own log.
- The slots are visited in another order: by address in D and G, in the order of the first store in C and E, and by page or piece in the others.
- The old memory had 32 MB. The pass of G looks at one bit for each 512 bytes of the whole memory, also if little was stored.
