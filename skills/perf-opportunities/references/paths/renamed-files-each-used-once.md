# Renamed files each used once

Problem: Pair new files with missing files by how much they are alike, best pairs first, and use each missing file only once.

Search words: rename detection, similarity, git, priority queue

## Versions

- **A**: the scores of all pairs are kept and sorted
- **B** `speexdsp-020`: only the four best scores of each new file are kept and sorted

## Go straight to

- use: number of scores that are kept (fewest scores): **B** (`speexdsp-020`). Gain over A 23x.

## Notes

- See the path `renamed-files-paired` if a missing file can be the source of several new files, and for faster ways to compare them.
- See the path `renamed-files-in-a-merge` if the task is a merge, where only files that the other side changed matter.
- Both take the same time: comparing the contents costs far more than the sort. B is about memory. The pairs were the same in these runs.
- Not exactly the same result: within the pairs: a new file whose four best partners are all taken gets none, although a fifth one may exist.
