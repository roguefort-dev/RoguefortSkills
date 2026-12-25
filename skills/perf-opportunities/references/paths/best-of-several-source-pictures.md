# Best of several source pictures

Problem: Find the best match of a block in one of four pictures.

Search words: motion estimation, sad, reference frame

## Versions

- **A**: each of the four pictures is searched by itself: a coarse search, then small windows around its three best places
- **B** `speexdsp-005`: a coarse search in all four; those that are more than 20 percent worse than the best are left out. Not if the difference may grow by no more than about one percent. Not exact.
- **C** `speexdsp-005`: the same with a limit of 100 percent. Not if the difference may grow by no more than about one percent. Not exact.
- **D**: a coarse search in all four; only the three best places of all are searched finely. Not if the difference may grow by no more than about one percent. Not exact.
- **E** `x264-013`: the pictures are searched in turn, and the search ends at the first one with a good match. Not exact.

## Go straight to

- hits: the first picture mostly holds a good match: **E** (`x264-013`). Gain over A 3.8-3.9x, B 1.85-2.2x, C 1.90-3.0x, D 1.92-2.0x.
  - If the result must be exact: **A**.
- hits: a good match is rare: **D**. Gain over A 1.89-2.0x, B 1.08-1.41x, C 1.47-1.95x, E 1.35-2.0x.
  - If the difference may grow by no more than about one percent: **E** (`x264-013`). Gain over A 0.99-1.43x.
    - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `motion-of-blocks-between-pictures` if there is one picture, or to make the search in each of them faster.
- The early end lives from a good order: put the picture first that won most often, usually the nearest in time.
- The first version is a short search too: for the exact best place each picture needs the full search.
- The small pictures are made once for each picture; that time is not in the numbers.
- Not exactly the same result: within the difference that is left: a picture that is left out may have held the best place. The versions that do not suit a limit of one percent may leave up to about a quarter more.
