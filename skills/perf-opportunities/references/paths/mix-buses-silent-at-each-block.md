# Mix buses silent at each block

Problem: Many sound buses must be silent at the start of each block, but only some are written in it.

Search words: silence, zeroing

## Versions

- **A**: all buses are set to zero at the start of the block
- **B** `sqlite-052`: each bus has a stamp; the first voice of a block copies its samples and sets the stamp, later ones add; a bus with an old stamp is not read
- **C** `x264-029`: the same with one byte for each bus; all bytes are cleared for each block
- **D** `ares-077`: a bit for each written bus; at the end of the block only those are set to zero
- **E**: a list of the written buses; at the end of the block only those are set to zero

## Go straight to

- hits: few or a quarter of the buses written: **B** (`sqlite-052`). Gain over A 1.17-370x, C 0.65-2.1x, D 1.11-1.87x, E 0.93-1.60x. Slower than C in "128 buses, 4 written, one voice each" (compiled with AVX-512).
- hits: all buses written: **A**. Gain over B 0.62-1.31x, C 0.81-1.22x, D 0.82-1.54x, E 1.16-1.61x. Slower than B in "128 buses, 128 written, one voice each" (compiled with AVX-512), C in "128 buses, 128 written, one voice each" (compiled with AVX-512), D in "128 buses, 128 written, one voice each" (compiled with AVX-512).
- Anything else: **C** (`x264-029`), the best over all measured cases without special needs. Gain over A 0.82-175x. Slower than A in "4096 buses, 4096 written, 2 to 8 voices each" (compiled with AVX-512).

## Notes

- See the path `clear-reused-hash-set` if the marked things are the slots of a set.
- With stamps or bytes every reader must look at the mark first: an unwritten bus still holds old samples.
- A stamp of 32 bits starts again at some time; set all stamps to zero then.
- Not exactly the same result: within the sign of zero: a copy keeps a negative zero, an addition to zero makes it positive.
