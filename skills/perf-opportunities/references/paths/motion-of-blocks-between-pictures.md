# Motion of blocks between pictures

Problem: For each block of a picture find the place in another picture that looks most alike.

Search words: motion estimation, hierarchical, search window, sad, pyramid

## Versions

- **A**: every position in the window is compared in full
- **B**: only every second row is compared. Not if the difference may grow by no more than about ten percent. Not if the difference may grow by no more than about one percent. Not exact.
- **C** `svtav1-010`: one test tells whether even and odd rows give the same error; only then every second row is compared. Not exact.
- **D** `opus-005`: a picture of a quarter of the size is searched first, then a small window around its best place. Not if the difference may grow by no more than about ten percent. Not if the difference may grow by no more than about one percent. Not exact.
- **E** `opus-005`: the same, with small windows around its three best places. Not if the difference may grow by no more than about one percent. Not exact.
- **F** `svtav1-011`: a coarse look sets the size of the window: small if the match is good and near. Not if the difference may grow by no more than about ten percent. Not if the difference may grow by no more than about one percent. Not exact.
- **G** `zstd-003` + `x264-044`: the place without a move is tested first; if it is good enough, there is no search. Not exact.
- **H** `zstd-003` + `x264-044` + `opus-005`: the same, and the small picture for all other blocks. Not if the difference may grow by no more than about ten percent. Not if the difference may grow by no more than about one percent. Not exact.

## Go straight to

- hits: most blocks did not move: **G** (`zstd-003` + `x264-044`). Gain over A 768-835x, B 402-444x, C 505-561x, D 49-59x, E 119-128x, F 82-87x, H 0.96-0.98x.
  - If the result must be exact: **A**.
- hits: most blocks moved: **D** (`opus-005`). Gain over A 12-18x, B 6.7-9.5x, C 7.1-17x, E 1.96-2.7x, F 1.81-4.6x, G 13-18x, H 1.00-1.03x.
  - If the difference may grow by no more than about ten percent: **E** (`opus-005`). Gain over A 6.1-6.6x, C 3.6-6.6x, G 6.1-6.6x.
    - If the difference may grow by no more than about one percent: **C** (`svtav1-010`). Gain over A 1.00-1.74x, G 1.00-1.80x.
      - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `small-moves-from-the-neighbours` if blocks move little and mostly like their neighbours.
- See the path `best-of-several-source-pictures` if there are several pictures to choose from.
- Every second row alone goes badly wrong for pictures of two fields or with still rows between moving ones; the test in front catches that.
- In strong noise the small picture and the coarse look miss the right place and leave far more difference; the full search, the test of the rows and the test for no move find it.
- The small pictures are made once for each picture; that time is not in the numbers.
- Not exactly the same result: within the difference that is left. On pictures that moved, the versions that do not suit a limit of ten percent leave up to about a seventh more in the cases here, those that do not suit a limit of one percent less than a tenth, the others at most about one percent.
