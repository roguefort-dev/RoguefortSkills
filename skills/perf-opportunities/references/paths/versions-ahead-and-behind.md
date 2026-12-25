# Versions ahead and behind

Problem: Count for each of many branches the versions that only the branch has and those that only the main line has.

Search words: ahead/behind, commit graph, git, reachability

## Versions

- **A**: two full sets for each branch, and their differences
- **B** `git-020` + `sqlite-050`: for each branch one walk back from both ends, highest level first; it ends when every version that waits was reached from both sides
- **C** `redis-010`: one walk for all branches, highest level first; each version holds a bit for every branch that reaches it
- **D** `git-103` + `dolphin-173`: for some versions a bitmap of everything behind them is stored; a walk ends at such a version; the open versions are taken from a stack. Not if no bitmaps can be stored next to the history.
- **E** `git-103` + `dolphin-173`: the same, but the version with the highest level is taken first. Not if no bitmaps can be stored next to the history.
- **F** `git-103` + `dolphin-173` + `croaring-001`: the same; pieces of the bitmaps that are empty or full are only marked as such. Not if no bitmaps can be stored next to the history.

## Go straight to

- size: 20,000 versions: **E** (`git-103` + `dolphin-173`). Gain over A 674-1813x, B 40-316x, C 4.7-17x, D 5.6-10x.
  - If no bitmaps can be stored next to the history: **C** (`redis-010`). Gain over A 54-237x, B 8.4-19x.
- size: 400,000 versions; use: the branches left the main line lately:
  - Compiled for plain x86-64: **C** (`redis-010`). Gain over B 6.8x, D 213x, E 1.10x, F 1.15x.
  - Compiled with AVX-512 allowed: **E** (`git-103` + `dolphin-173`). Gain over B 8.4x, C 1.30x, D 246x, F 1.10x.
    - If no bitmaps can be stored next to the history: **C** (`redis-010`). Gain over B 6.4x.
- size: 400,000 versions; use: the branches left the main line long ago: **E** (`git-103` + `dolphin-173`). Gain over B 169-199x, C 11-13x, D 75-90x, F 1.03-1.06x.
  - If no bitmaps can be stored next to the history: **C** (`redis-010`). Gain over B 15-16x.
- Anything else: **C** (`redis-010`), the best over all measured cases without special needs. Gain over A 54-237x.

## Notes

- See the path `bitmaps-of-chosen-versions` for how the bitmaps are made.
- See the path `versions-behind-one-start` if the question is which of some marked versions lie behind one branch.
- See the path `starts-that-reach-a-version` if the question is which branches contain a version.
- See the path `rejected-versions-of-a-package` if the versions are those of a package and not of a history.
- See the path `objects-behind-some-but-not-others` if the versions are to be listed for a few starting points.
- With branches that left the main line lately in the large history, bitmaps gained nothing sure over one walk for all branches: the plain build was a little slower with them, the build with all instructions faster. Do not store them for that case alone.
- One word holds the marks of about 60 branches. More branches take more words or more walks.
- Take the version with the highest level first. The same walk with a stack was many times slower.
- A bitmap was stored for about every two hundredth part of the history. New versions are walked until the next bitmap.
