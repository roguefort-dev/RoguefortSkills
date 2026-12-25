# Cells and repetitions in groups of lanes

Problem: Run a grid of cells and repetitions in groups of 32 lanes, where the program depends on the cell.

Search words: uber shader, wavefront, simt

## Versions

- **A**: the lanes of a group take neighbouring cells, so a group needs many programs
- **B** `mesa-170`: the lanes of a group take the repetitions of one cell, so a group needs a single program
- **C** `ffx-034`: as B, and the cells are ordered by program, so that neighbouring groups run the same program, too

## Go straight to

- size: any (fewest units per item for programs): **B** (`mesa-170`). Gain over A 5.1x, C 1.00x.

## Notes

- See the path `programs-in-groups-of-lanes` if the items are a list and the program changes from item to item.
- Nothing was timed: a model counts units of work. Assumed: a group runs every program that one of its lanes needs, 10 to 200 units each. Only the data of the cells were counted as memory; data of the repetitions would change that.
- B and C need at least as many repetitions as a group has lanes. The model counts nothing for a change of program from group to group, so C shows no gain over B here.
- Not exactly the same result: within the order in which the items run, so they must not depend on each other.
