# Small pictures into a shared one

Problem: New small pictures, such as letters, are placed in a large shared picture in the memory of the graphics card in each frame.

Search words: texture atlas, glyph, upload, staging

## Versions

- **A**: each small picture is sent on its own at once
- **B** `duckstation-006`: a copy of the shared picture lies in normal memory; the box around all new pictures is sent once a frame. Takes more memory.
- **C** `duckstation-006` + `duckstation-331`: the same, but only pictures near each other share a box, and all boxes go out together. Takes more memory.
- **D** `flycast-126`: no copy: all pictures are sent in one submission with a command for each

## Go straight to

- rate: one new picture in a frame (fewest ns by the model): **A**. Gain over B 1.00x, C 1.00x, D 1.00x.
- rate: several new pictures in a frame (fewest ns by the model): **C** (`duckstation-006` + `duckstation-331`). Gain over A 2.8-46x, B 1.09-12x, D 1.00-6.6x.
  - If memory is tight: **D** (`flycast-126`). Gain over A 2.8-7.0x.

## Notes

- Nothing was timed. The model assumes 2,000 ns for a submission, 300 ns for a command, 0.1 ns for each byte sent and 0.03 ns for each byte written into the copy. The work to join boxes is not counted.
- One box for all is bad if the pictures lie far apart: it then sends nearly the whole shared picture.
- The card can still read the old picture while the new part is copied; the command must stand in the same queue.
- B and C are right only if nothing else writes into the shared picture, not even the card itself; else a box puts old bytes over the newer ones.
