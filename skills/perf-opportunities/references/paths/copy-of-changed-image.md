# Copy of changed image

Problem: Keep a second copy of a large two-dimensional buffer up to date after each round of writes.

Search words: shadow copy, dirty rectangle, tile, upload, texture

## Versions

- **A**: the whole buffer is copied
- **B** `duckstation-006`: one rectangle around all writes is copied
- **C** `duckstation-267`: a flag for each row that was written; these rows are copied in full
- **D** `ares-077` + `ffx-009`: a bit for each tile of 32 x 32; neighbouring tiles with a bit are copied as one run
- **E** `duckstation-267`: a list of the written rectangles; each is copied
- **F**: no record of the writes: each row is compared with the copy and copied if it differs

## Go straight to

- shape: up to 64 small areas that hardly overlap: **E** (`duckstation-267`). Gain over A 1.04-272x, B 0.76-635x, C 1.11-21x, D 0.99-7.7x, F 1.13-396x. Slower than B in "512x512 image, writes: 8 close" (compiled for plain x86-64).
- shape: everything was written: **A**. Gain over B 0.98-1.00x, C 0.98-1.03x, D 0.93-1.02x, E 0.97-1.08x, F 0.92-1.04x.
- Anything else: **E** (`duckstation-267`), the best over all measured cases without special needs. Gain over A 0.92-272x.

## Notes

- All versions but A and F need every write to be recorded: a write that goes past the record is lost in the copy.
- If areas overlap a lot or their number has no limit, take D: E copies the same place again for each area, and its list grows.
