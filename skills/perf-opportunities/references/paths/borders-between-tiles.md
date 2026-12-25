# Borders between tiles

Problem: Tiles are worked on by several threads, and each border between two tiles needs both of them finished.

Search words: deblocking, dependency, counter

## Versions

- **A**: all threads wait until every tile is done, then they share the borders
- **B** `ffmpeg-220`: one thread makes all borders after the tiles
- **C** `ffx-031`: the thread that finishes the last tile makes all borders at once
- **D** `ffx-031`: each border has a counter; the thread that finishes the second of its two tiles makes it
- **E** `ffx-031` + `faiss-094`: the same, and the dearest tiles are handed out first. Not if nobody can say beforehand which tiles are dear.

## Go straight to

- shape: many tiles for each thread, no very dear ones; threads: 2 to 8 (fewest percent): **E** (`ffx-031` + `faiss-094`). Gain over A 1.02-1.08x, B 1.15-1.96x, C 1.15-1.96x, D 1.00-1.06x.
  - If nobody can say beforehand which tiles are dear: **D** (`ffx-031`). Gain over A 1.02x, B 1.15-1.87x, C 1.15-1.87x.
- shape: few tiles for each thread, or a few very dear ones; threads: 2 to 8 (fewest percent): **E** (`ffx-031` + `faiss-094`). Gain over A 1.04-1.34x, B 1.17-2.2x, C 1.17-2.2x, D 1.02-1.32x.
  - If nobody can say beforehand which tiles are dear: **D** (`ffx-031`). Gain over A 1.02-1.03x, B 1.13-1.68x, C 1.13-1.68x.

## Notes

- The counter needs an operation that adds and returns in one step, and the results of the first tile must be visible to the second thread (release and acquire).
