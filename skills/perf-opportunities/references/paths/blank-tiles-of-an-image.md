# Blank tiles of an image

Problem: Cut a picture into tiles and make, encode and store each one, though many may be blank paper.

Search words: uniform tile, deduplicate, png

## Versions

- **A**: every tile is made, encoded and stored
- **B** `libvips-017`: a made tile is compared with the paper value by value; if all are near it, it is left out. Not if every tile must be stored.
- **C** `libvips-017`: the same, but the largest difference of a whole line is tested once. Not if every tile must be stored.
- **D** `libvips-005`: tiles outside the known rectangle of the content are not even made. Not if nobody knows where the content lies. Not if every tile must be stored.
- **E** `libvips-005` + `libvips-017`: the rectangle first, inside it the test for each line. Not if nobody knows where the content lies. Not if every tile must be stored.

## Go straight to

- shape: a blank border around the content: **D** (`libvips-005`). Gain over A 4.2-4.7x, B 1.82-2.2x, C 1.42-1.86x, E 0.97-1.01x.
  - If nobody knows where the content lies: **C** (`libvips-017`). Gain over A 2.3-3.3x, B 1.11-1.44x.
    - If every tile must be stored: **A**.
- shape: blank tiles scattered everywhere: **C** (`libvips-017`). Gain over A 1.58-2.1x, B 1.11-1.20x, D 1.61-2.1x, E 0.94-1.06x.
  - If every tile must be stored: **A**.
- shape: hardly a blank tile: **A**. Gain over B 1.00-1.02x, C 0.98-1.02x, D 0.93-1.02x, E 1.00-1.01x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- What reads the tiles must show paper for a tile that is missing.
- Not exactly the same result: within the test for blank: a tile that is left out may differ by two steps from the paper colour that is shown for it.
