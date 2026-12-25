# Tiles of a picture that hardly changes

Problem: Finished tiles of a picture lie in a small fast buffer; bring them into the picture in main memory, where most tiles are the same as in the last picture.

Search words: emulation, dirty, blit, checksum

## Versions

- **A**: every tile is written
- **B** `dolphin-081`: a checksum over 64 words of the tile is compared with the one of the last picture; an equal tile is not written. Not exact.
- **C** `mesen2-107`: the tile is compared with the stored one and written if they differ
- **D** `flycast-179`: a CRC-32C over the whole tile, made with the instruction for it, is compared with that of the last picture

## Go straight to

- hits: up to 5% of the tiles change: **B** (`dolphin-081`). Gain over A 5.3-9.1x, C 8.8-14x, D 3.6-5.1x. B leaves some changed tiles with their old content; use it only where that may be seen.
  - If the result must be exact: **D** (`flycast-179`). Gain over A 1.47-1.76x, C 2.4-2.8x.
- hits: half of the tiles change: **B** (`dolphin-081`). Gain over A 1.56-1.63x, C 2.3x, D 1.79-1.81x. B leaves some changed tiles with their old content; use it only where that may be seen.
  - If the result must be exact: **A**. Gain over C 1.40-1.47x, D 1.10-1.16x.
- use: writes to main memory are dear and are counted; hits: up to half of the tiles change (fewest bytes): **B** (`dolphin-081`). Gain over A 2.1-20x, C 1.10-1.11x, D 1.10-1.11x.
  - If the result must be exact: **D** (`flycast-179`). Gain over A 1.93-18x, C 1.00x.
- hits: all tiles change: **A**. Gain over B 0.94-1.00x, C 1.25-1.28x, D 1.54-1.55x.
- Anything else: **D** (`flycast-179`), the best over all measured cases without special needs. Gain over A 0.64-1.76x. Slower than A in "100% of the tiles change: ns per tile" (compiled for plain x86-64).

## Notes

- See the path `parts-of-a-picture-known-to-be-unchanged` if the work on a tile is dear and could be saved, too.
- A checksum made of 64-bit multiplications took longer than writing the tile, whatever the share of changed tiles.
- Two different tiles can have the same checksum. With D this is very rare by accident, but it can be done on purpose.
- If tiles change by single pixels or in small places, B misses many of them.
- C reads the stored tile, so it saves the write but not the way to main memory.
- The stored picture was pushed out of the caches before each new picture, so it lay in main memory.
- Not exactly the same result: within some changed tiles that B leaves as they were: about 5 to 15 of 100 changed tiles, those with small changes.
