# Workers over a forward source

Problem: Let several threads work on the tiles of a picture whose source can only be read forward, row after row.

Search words: scanline, decode, producer, sliding, lazy image

## Versions

- **A**: each thread takes every n-th tile. Needs several free threads.
- **B** `ffmpeg-222`: a free thread takes the next tile under a short lock. Needs several free threads.
- **C** `libvips-076`: the same, but a new row is begun only when the row before the last one is finished. Needs several free threads.
- **D** `melonds-024`: one thread reads the rows ahead; the others take tiles of rows that are there. Needs several free threads.

## Go straight to

- shape: all tiles cost the same; size: 4 threads, or 40 tiles in a row: **A**. Gain over B 0.98-1.00x, C 0.98-1.01x, D 0.94-1.01x.
- shape: all tiles cost the same; size: 8 threads, 6 tiles in a row: **D** (`melonds-024`). Gain over A 1.31-1.32x, B 1.03x, C 1.09-1.10x.
- shape: tiles of very different cost, or threads that are held up now and then: **D** (`melonds-024`). Gain over A 1.06-1.70x, B 0.99-1.11x, C 1.00-2.8x.

## Notes

- See the path `rows-of-uneven-length-in-threads` if the source can be read at any place.
- C is about memory: at most 2 rows of the source had to be kept, with the others up to 64. It waits most when a row has fewer tiles than there are threads.
- Reading a row of the source cost a few microseconds here, far less than its tiles. A slow source, for which D is made, was not measured.
