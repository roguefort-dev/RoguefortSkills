# Halving point of a history

Problem: Find the version in a history with merges that splits the open versions best into two halves: those it contains and the rest.

## Versions

- **A**: for each version, a search through all its ancestors counts them
- **B** `git-028`: only a merge counts by a search; a version with one parent has the count of the parent plus one
- **C** `box2d-001` + `dolphin-173`: a row of bits for each version, joined from the rows of its parents, which come earlier in the list; the set bits are counted
- **D** `box2d-001` + `dolphin-173` + `git-028`: the same rows, but bits are counted only at merges
- **E** `faiss-003`: a search for each version, stopped at the first split that is close to a half. Not if the very best split is needed.
- **F** `faiss-003` + `git-028`: the same, and a version with one parent takes the count of the parent plus one. Not if the very best split is needed.
- **G** `faiss-003` + `box2d-001` + `dolphin-173` + `git-028`: rows of bits, counted only at merges, and the first good split ends the search. Not if the very best split is needed.

## Go straight to

- shape: many merges: **G** (`faiss-003` + `box2d-001` + `dolphin-173` + `git-028`). Gain over A 47-213x, B 17-333x, C 1.51-4.2x, D 1.18-1.88x, E 13-134x, F 4.3-77x.
  - If the very best split is needed: **D** (`box2d-001` + `dolphin-173` + `git-028`). Gain over A 27-180x, B 9.9-207x, C 1.16-2.2x.
- size: hundreds of versions; shape: nearly one line: **F** (`faiss-003` + `git-028`). Gain over A 77-89x, B 1.96-2.0x, C 2.8-4.7x, D 1.82-2.1x, E 33-34x, G 1.53-1.80x.
  - If the very best split is needed: **B** (`git-028`). Gain over A 39-44x, C 1.44-2.3x, D 0.93-1.04x.
- size: thousands of versions; shape: nearly one line: **G** (`faiss-003` + `box2d-001` + `dolphin-173` + `git-028`). Gain over A 304-433x, B 4.5-25x, C 2.1-14x, D 1.07-1.36x, E 131-186x, F 2.1-5.9x.
  - If the very best split is needed: **D** (`box2d-001` + `dolphin-173` + `git-028`). Gain over A 269-403x, B 3.9-18x, C 1.87-12x.
- Anything else: **D** (`box2d-001` + `dolphin-173` + `git-028`), the best over all measured cases without special needs.

## Notes

- The rows of bits need one bit for each version, in a row for each version that still has children to come. At worst the memory grows with the square of the number of versions.
- Versions with rows of bits, and those that add one to the parent, need a list in which parents come before their children.
- Not exactly the same result: within which version is taken if several split equally well; E, F and G take the first one that is close to a half.
