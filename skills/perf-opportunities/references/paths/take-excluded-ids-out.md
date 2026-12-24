# Take excluded ids out

Problem: Copy a sorted list of ids without those of a second sorted list.

## Versions

- **A**: a search in the excluded ids for each id
- **B** `kafka-011`: one walk through both lists
- **C** `kafka-011`: one walk without branches
- **D** `croaring-003`: jump to each excluded id, copy the run between
- **E**: a binary search for each excluded id, copy the run between
- **F** `croaring-060`: blocks of 8 compared all with all
- **G**: a bitset of the excluded ids

## Go straight to

- more than about 1% excluded: **F** (`croaring-060`). Faster than A 9.8-46x, B 1.8-8.2x, C 3.3-7.3x, D 1.04-11x, E 3.0-39x, G 1.41-2.9x.
- few excluded: **D** (`croaring-003`). Faster than A 3.0-49x, B 4.2-13x, C 6.0-26x, E 0.98-2.4x, F 1.45-11x, G 2.8-10.0x.
