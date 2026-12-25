# One reordering of many blocks

Problem: Bring the items of many blocks into the same fixed new order.

Search words: permute, transpose, channel order

## Versions

- **A**: the items are gathered into a second buffer and copied back
- **B** `ffmpeg-285`: a list with one place of each circle of the order is made once; each circle is followed with one item in the hand. Not if the order is used only once, or changes from block to block.
- **C** `kfr-044`: the circles are followed, and a map with one bit for each place tells which ones are done
- **D**: the items are gathered into a second buffer, and the two buffers change their roles. Not if the result has to stand in the same memory.
- **E** `rayon-008`: items are only exchanged; a source that lies before the present place is followed on through the order

## Go straight to

- order: random; size: any: **D**. Gain over A 1.16-1.42x, B 1.15-17x, C 2.5-18x, E 2.5-184x.
  - If the result has to stand in the same memory: **A**. Gain over B 0.92-12x, C 2.0-13x, E 2.0-131x.
- order: reversed bits; size: up to a few hundred items: **D**. Gain over A 1.15-1.28x, B 1.11-1.43x, C 1.97-4.5x, E 1.86-2.9x.
  - If the result has to stand in the same memory: **A**. Gain over B 0.87-1.18x, C 1.54-3.7x, E 1.50-2.4x. Slower than B in "16 items, reversed bits" (compiled with AVX-512).
- order: reversed bits; size: about 8,000 items: **B** (`ffmpeg-285`). Gain over A 1.20-1.28x, C 1.64-1.68x, D 1.09-1.18x, E 1.30-1.32x.
  - If the order is used only once, or changes from block to block: **A**. Gain over C 1.31-1.37x, D 0.91-0.92x, E 1.03-1.09x.
- order: reversed bits; size: a million items: **C** (`kfr-044`). Gain over A 1.27-1.38x, B 1.30-1.33x, D 1.19-1.34x, E 1.26-1.32x.
- order: only 1 item in 16 moves; size: up to about 8,000 items: **B** (`ffmpeg-285`). Gain over A 1.94-4.2x, C 2.7-8.6x, D 1.58-3.6x, E 2.4-11x.
  - If the order is used only once, or changes from block to block: **D**. Gain over A 1.17-1.35x, C 1.68-2.6x, E 1.44-3.2x.
    - If the result has to stand in the same memory: **A**. Gain over C 1.35-2.1x, E 1.15-2.7x.
- order: only 1 item in 16 moves; size: a million items: **D**. Gain over A 1.72-1.92x, B 1.79-2.3x, C 3.8-4.8x, E 17-22x.
  - If the result has to stand in the same memory: **A**. Gain over B 1.04-1.20x, C 2.2-2.5x, E 10-11x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `rectangle-turned-in-place` if the order is that of turning a matrix.
- See the path `moves-that-happen-at-once` if the order is known when the code is made.
- Memory beside the order: A and D a second block, B 4 bytes for each circle, C one bit for each item, E nothing.
- Items of 8 bytes. With large items exchanges cost less against the reading of the order; that was not timed here.
