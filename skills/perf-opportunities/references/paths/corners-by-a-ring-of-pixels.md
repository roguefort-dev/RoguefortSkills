# Corners by a ring of pixels

Problem: Mark a pixel as a corner if 9 neighbours in a row on a ring of 16 are all brighter or all darker than it by more than a limit; its score is the largest limit for which that holds.

Search words: fast corner, keypoint, feature detection

## Versions

- **A**: every pixel is tested; a corner is tested again with the limit plus 1, plus 2 and so on until it fails
- **B**: two opposite pairs of the ring are looked at first; then the full test, and the score comes from the smallest and the largest difference of each arc
- **C** `snes9x-026`: a table over the difference of two bytes says darker, brighter or neither; opposite pixels are joined with OR, the pairs with AND
- **D** `opencv-063`: no test: the score of every pixel, 32 side by side, and scores up to the limit become 0
- **E** `opus-030` + `opencv-063`: for 32 pixels together two opposite pairs are tested in 16 bits; only if one of the 32 passes, the scores are worked out
- **F** `ffmpeg-086` + `opencv-063`: the same, but the test stays in bytes, with additions that stop at 0 and 255
- **G**: the test of E in bytes, then an exact test of 32 pixels in bytes, then the score of each corner alone

## Go straight to

- shape: flat or drawn pictures, where whole blocks of 32 pixels hold no candidate: **F** (`ffmpeg-086` + `opencv-063`). Gain over A 29-216x, B 4.3-22x, C 3.9-13x, D 1.61-14x, E 1.02-1.34x, G 1.71-5.3x.
- shape: rough pictures, with noise larger than the limit: **D** (`opencv-063`). Gain over A 46-118x, B 24-60x, C 12-25x, E 1.03-1.08x, F 1.03-1.05x, G 6.7-9.1x.
- Anything else: **F** (`ffmpeg-086` + `opencv-063`), the best over all measured cases without special needs. Gain over A 29-216x.

## Notes

- D to G need rows of at least 38 pixels: the last block of a row overlaps the one before it.
- The three outermost rows and columns get no score. The limit may be 1 to 254. With a limit of 0 a corner can have the score 0, which also means "no corner".
- Keeping only the strongest of neighbouring corners is a step of its own and not in these times.
