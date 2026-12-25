# Halving point of a history

Problem: Find the version in a history with merges that splits the open versions best into two halves: those it contains and the rest.

Search words: bisect, ancestor, commit graph, popcount, git

## Versions

- **A**: for each version, a search through all its ancestors counts them
- **B** `git-028`: only a merge counts by a search; a version with one parent has the count of the parent plus one
- **C** `box2d-001` + `dolphin-173`: a row of bits for each version, joined from the rows of its parents, which come earlier in the list; the set bits are counted
- **D** `box2d-001` + `dolphin-173` + `git-028`: the same rows, but bits are counted only at merges
- **E** `faiss-003`: a search for each version, stopped at the first split that is close to a half. Not if the very best split is needed.
- **F** `faiss-003` + `git-028`: the same, and a version with one parent takes the count of the parent plus one. Not if the very best split is needed.
- **G** `faiss-003` + `box2d-001` + `dolphin-173` + `git-028`: rows of bits, counted only at merges, and the first good split ends the search. Not if the very best split is needed.

## Go straight to

- shape: many merges: **G** (`faiss-003` + `box2d-001` + `dolphin-173` + `git-028`). Gain over A 47-236x, B 17-292x, C 1.72-4.7x, D 1.14-2.1x, E 14-145x, F 4.4-73x.
  - If the very best split is needed: **D** (`box2d-001` + `dolphin-173` + `git-028`). Gain over A 30-178x, B 11-195x, C 1.16-2.3x.
- size: hundreds of versions; shape: nearly one line: **F** (`faiss-003` + `git-028`). Gain over A 86-87x, B 2.0-2.1x, C 2.8-4.5x, D 1.90-1.99x, E 34-35x, G 1.44-1.55x.
  - If the very best split is needed: **B** (`git-028`). Gain over A 42x, C 1.32-2.2x, D 0.94-0.95x.
- size: thousands of versions; shape: nearly one line: **G** (`faiss-003` + `box2d-001` + `dolphin-173` + `git-028`). Gain over A 276-666x, B 4.0-44x, C 3.2-17x, D 1.25-1.36x, E 120-286x, F 1.73-11x.
  - If the very best split is needed: **D** (`box2d-001` + `dolphin-173` + `git-028`). Gain over A 213-523x, B 3.1-33x, C 2.5-13x.
- Anything else: **D** (`box2d-001` + `dolphin-173` + `git-028`), the best over all measured cases without special needs. Gain over A 30-523x.

## Notes

- See the path `versions-behind-one-start` if it is asked which of some known versions lie behind a branch.
- The rows of bits need one bit for each version, in a row for each version that still has children to come. At worst the memory grows with the square of the number of versions.
- Versions with rows of bits, and those that add one to the parent, need a list in which parents come before their children.
- Not exactly the same result: within which version is taken if several split equally well; E, F and G take the first one that is close to a half.
