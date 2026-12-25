# Tiles that do not divide by the threads

Problem: Each tile is a sum over many rows of equal cost, and whole tiles are given to threads, although their number does not divide by that of the threads.

Search words: load balance, static schedule, partial sums, remainder

## Versions

- **A**: tile after tile goes to the threads in turn
- **B** `eigen-122` + `onetbb-060`: neighbouring tiles for each thread, the same number for all and one more for the first ones
- **C** `eigen-119`: borders at equal shares of the running total of rows, moved to the nearest border of a tile
- **D** `ffmpeg-222`: a shared counter hands the next tile to the thread that is free
- **E** `ggmlvk-043`: the same number of rows for each thread, also across borders of tiles; the caller adds up the sums of tiles that were cut. Not if the results of two halves of a tile cannot be joined.
- **F**: every tile is cut into one piece for each thread; the caller adds up all pieces. Not if the results of two halves of a tile cannot be joined.

## Go straight to

- shape: one or two tiles for each thread, all of one size: **E** (`ggmlvk-043`). Gain over A 1.19-1.70x, B 1.18-1.70x, C 1.21-1.71x, D 1.19-1.70x, F 0.98-1.44x.
  - If the results of two halves of a tile cannot be joined: **A**. Gain over B 0.98-1.00x, C 0.97-1.06x, D 0.98-1.02x.
- shape: a few tiles, one of which holds half of all rows: **E** (`ggmlvk-043`). Gain over A 2.3-3.0x, B 2.4-3.0x, C 2.4-3.0x, D 2.4-3.0x, F 0.99-1.25x.
  - If the results of two halves of a tile cannot be joined: **A**. Gain over B 1.00-1.01x, C 0.99-1.02x, D 1.00-1.01x.
- shape: many tiles for each thread, all of one size: **A**. Gain over B 0.89-1.00x, C 0.89-1.01x, D 1.00-1.11x, E 0.89-0.99x, F 0.98-1.84x. Slower than B in "1,000 rows in 100 tiles" (compiled with AVX-512), C in "1,000 rows in 100 tiles" (compiled with AVX-512), E in "1,000 rows in 100 tiles" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `rows-of-uneven-length-in-threads` if the parts are rows of a table that differ in length.
- See the path `rows-of-a-triangle-in-threads` if each part is longer than the one before by a fixed amount.
- See the path `uneven-shares-of-threads` if the cost of an item is not known before.
- With E a thread has at most two tiles that are cut, one at each end of its share. F adds up a piece from each thread for every tile, which costs time if tiles are many and small.
- Sums of whole numbers come out the same. Sums of floats differ in rounding if a tile is cut.
- The threads were waiting in a loop already. If they must be woken first, small jobs gain less.
