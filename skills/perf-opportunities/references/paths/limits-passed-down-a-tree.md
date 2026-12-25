# Limits passed down a tree

Problem: Walk down a tree where each node needs the range that is still possible for each key.

Search words: undo, kd-tree, bounds

## Versions

- **A**: both children get a new copy of all ranges
- **B**: one child gets a copy, the other one the ranges of the parent
- **C**: the copies lie in one array, with a part for each level
- **D** `libjxl-076`: one shared set of ranges; each node changes one limit and restores it on return
- **E** `jpegturbo-009`: a loop with its own stack; a log of the changes is taken back to the last branch
- **F** `x264-072`: each node adds a record of its change with a link to the record before; a range is found by going back

## Go straight to

- size: any: **D** (`libjxl-076`). Gain over A 4.8-15x, B 3.0-8.1x, C 1.35-5.4x, E 0.92-1.31x, F 1.60-50x.

## Notes

- See the path `state-changed-and-put-back` if one state is changed in place on the way down and must be restored on the way back.
- A to D use the call stack for each level, so a damaged, very deep tree can overflow it; E and F do not.
