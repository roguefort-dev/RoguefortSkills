# Parts of a picture known to be unchanged

Problem: Work on every tile of a picture that is mostly the same as the one before, and say which results changed.

Search words: dirty rectangle, damage, memcmp, tile hash

## Versions

- **A**: every tile is worked on
- **B** `x264-018`: whoever draws marks the tiles it touches; only marked ones are worked on. Not if nobody can say what was drawn.
- **C** `snes9x-157`: each tile is compared with a copy of the last picture and worked on if it differs. Takes more memory.
- **D** `melonds-168`: one flag says whether anything was drawn; if not, nothing is done. Not if nobody can say what was drawn.

## Go straight to

- hits: nothing changes: **D** (`melonds-168`). Gain over A 31986-2050000x, B 40-1791x, C 474-17060x.
  - If nobody can say what was drawn: **C** (`snes9x-157`). Gain over A 64-850x.
    - If memory is tight: **A**.
- hits: about 1 tile in 100 changes; use: only touched tiles are marked: **B** (`x264-018`). Gain over A 88-101x, C 1.09-3.0x, D 88-101x.
  - If nobody can say what was drawn: **C** (`snes9x-157`). Gain over A 30-93x.
    - If memory is tight: **A**.
- hits: about 1 tile in 100 changes; use: four times as many tiles are marked as change: **C** (`snes9x-157`). Gain over A 30-91x, B 1.32-3.5x, D 31-91x.
  - If memory is tight: **B** (`x264-018`). Gain over A 23-26x, D 23-26x.
    - If nobody can say what was drawn: **A**.
- hits: 1 tile in 10 changes, but only in one picture of 10: **B** (`x264-018`). Gain over A 78-105x, C 1.09-2.5x, D 7.8-11x.
  - If nobody can say what was drawn: **C** (`snes9x-157`). Gain over A 36-96x.
    - If memory is tight: **A**.
- hits: all tiles change: **A**. Gain over B 1.00x, C 0.93-1.04x, D 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `tiles-of-a-picture-that-hardly-changes` if the finished tiles only have to be copied to main memory.
- See the path `copy-of-changed-image` if a second copy of a picture is kept up to date.
- B is wrong as soon as one change is not marked. Keep a way to run it with the comparison of C as a test.
- C reads the whole picture each time, and its copy is as large as the picture.
- B and C can be joined: only marked tiles are compared. That was not timed.
- The work on a tile was a stand-in of a fraction of a microsecond up to a few microseconds. The dearer the work, the more a skipped tile saves.
