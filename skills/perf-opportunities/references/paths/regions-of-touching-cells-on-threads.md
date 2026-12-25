# Regions of touching cells on threads

Problem: Give every set cell of a large picture the number of its region, with several threads.

Search words: connected component, parallel union-find, labeling, stripes

## Versions

- **A** `libvips-010`: one thread: one group for each run of set cells, joined with the runs above that touch it
- **B** `opencv-119` + `libvips-010`: each thread joins the runs of its own stripe of rows without atomic steps; one thread then joins across the borders of the stripes. Needs several free threads.
- **C** `jolt-067` + `libvips-010`: all threads find the runs, then all join them in one shared set with atomic steps; the higher root is linked to the lower one. Needs several free threads.

## Go straight to

- threads: 4 to 6: **B** (`opencv-119` + `libvips-010`). Gain over A 2.7-4.9x, C 0.99-1.10x.
  - On one thread: **A** (`libvips-010`).

## Notes

- See the path `regions-of-touching-cells` for one thread, and for the versions with cells and blocks.
- See the path `groups-joined-by-links` if the links are no neighbours in a grid.
- B and C differ by no more than a few percent here. B needs no atomic step.
- In both one thread gives the final numbers to all runs, and all threads fill the picture.
- The threads were running already and waited awake; the time to start threads is not in the figures.
