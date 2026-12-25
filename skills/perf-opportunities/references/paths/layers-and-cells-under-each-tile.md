# Layers and cells under each tile

Problem: Draw a picture tile by tile from many small layers that lie anywhere, in their order.

Search words: bin, compositing, painter

## Versions

- **A**: every layer is drawn into every tile, also where it is empty
- **B** `ppsspp-184`: for each tile, a layer that does not touch it is left out by four comparisons
- **C** `filament-004`: first each layer sets its bit in all tiles that it touches; each tile then walks over its set bits

## Go straight to

- use: the layers are drawn, which takes most of the time: **C** (`filament-004`). Gain over A 23-27x, B 1.00-1.03x.
- use: only the choice of the layers counts: **C** (`filament-004`). Gain over B 2.9-19x.
- Anything else: **C** (`filament-004`), the best over all measured cases without special needs. Gain over A 23-27x.

## Notes

- See the path `cells-of-a-grid-under-a-tile` if the parts are cells of a regular grid.
- The bits must be made again if a layer moves. A bit for each layer keeps the order of the layers.
- In C a layer that reaches over the border of the picture must be cut there before its bits are set.
