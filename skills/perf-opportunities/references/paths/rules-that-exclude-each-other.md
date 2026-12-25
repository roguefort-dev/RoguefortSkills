# Rules that exclude each other

Problem: Pairs of items must not be used together; split the work into cases in which one item of each pair is switched off.

Search words: graph coloring, branching, resolver, conflict

## Versions

- **A**: each pair doubles the list: one copy of a case switches off the first item, the other copy the second one
- **B** `mold-015`: the same, and equal cases are removed with a hash set after each pair
- **C** `uv-013`: a case is doubled only if it has switched off neither item of the pair
- **D** `dolphin-173`: each pair doubles the list, and a case is one word with a bit for each item. Not if there are more than 64 items.
- **E** `uv-013` + `dolphin-173`: words of bits, and a case is doubled only if neither bit is set. Not if there are more than 64 items.
- **F** `uv-013` + `dolphin-173`: the same, and at the end each case is dropped that switches off all that another one does, and more. Not if there are more than 64 items.

## Go straight to

- use: the time to make the list: **E** (`uv-013` + `dolphin-173`). Gain over A 101-674x, B 81-1539x, C 8.3-57x, D 0.96-7.4x, F 1.44-108x.
  - If there are more than 64 items: **C** (`uv-013`). Gain over A 1.83-81x, B 4.0-185x.
- use: the work that follows for each case, so few cases count (fewest cases): **F** (`uv-013` + `dolphin-173`). Gain over A 1.00-512x, B 1.00-512x, C 1.00-5.5x, D 1.00-512x, E 1.00-5.5x.
  - If there are more than 64 items: **C** (`uv-013`). Gain over A 1.00-93x, B 0.38-93x. Slower than B in "five items exclude each other: cases" (compiled for plain x86-64).

## Notes

- The work for each case was not timed. If it is a whole search, take F.
- Pairs that share no item double the list each time in every version. Set a limit for the number of cases if strangers write the pairs.
- F compares each case with the others at the end, which is dear if there are many and none can be dropped.
- Not exactly the same result: within different lists of cases; each list covers every allowed choice.
