# Files that differ between folder trees

Problem: List the files that differ between a folder tree and one or several older versions of it; each folder is stored with a hash.

Search words: merkle, tree diff, git, subtree

## Versions

- **A**: each tree becomes a table of all names, the tables are compared, the lists of several versions are intersected
- **B**: each tree becomes a sorted list of all names, the lists are compared
- **C** `git-057`: all trees are walked together, every folder is opened
- **D** `polars-046`: two trees are walked together, folders with equal hashes are skipped; several versions one after the other
- **E** `git-057` + `polars-046`: all trees are walked together, a folder is skipped if any old version has the same hash
- **F** `box2d-020`: a saved list of the last version, in which each unchanged folder is one entry

## Go straight to

- shape: two trees, some files changed: **D** (`polars-046`). Gain over A 6.4-154x, B 5.7-136x, C 1.82-41x, E 0.97-1.00x, F 0.99-1.05x.
- shape: one tree against two or more older ones: **E** (`git-057` + `polars-046`). Gain over A 64-65x, B 56-61x, C 16x, D 2.4-3.6x.
- Anything else: **E** (`git-057` + `polars-046`), the best over all measured cases without special needs. Gain over A 6.5-156x.

## Notes

- See the path `folder-tree-merged-from-three-versions` if the changes of two sides must be joined into one tree.
- D, E and F trust equal hashes: use a long hash, and a cryptographic one if others can write the files.
