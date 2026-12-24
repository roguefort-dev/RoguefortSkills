# Files that differ between folder trees

Problem: List the files that differ between a folder tree and one or several older versions of it; each folder is stored with a hash.

## Versions

- **A**: each tree becomes a table of all names, the tables are compared, the lists of several versions are intersected
- **B**: each tree becomes a sorted list of all names, the lists are compared
- **C** `git-057`: all trees are walked together, every folder is opened
- **D** `polars-046`: two trees are walked together, folders with equal hashes are skipped; several versions one after the other
- **E** `git-057` + `polars-046`: all trees are walked together, a folder is skipped if any old version has the same hash
- **F** `box2d-020`: a saved list of the last version, in which each unchanged folder is one entry

## Go straight to

- shape: two trees, some files changed: **D** (`polars-046`). Gain over A 7.3-173x, B 5.9-140x, C 1.82-42x, E 0.99-1.00x, F 0.99-1.03x.
- shape: one tree against two or more older ones: **E** (`git-057` + `polars-046`). Gain over A 72-83x, B 55-65x, C 16x, D 2.4-3.5x.
- Anything else: **E** (`git-057` + `polars-046`), the best over all measured cases without special needs.

## Notes

- D, E and F trust equal hashes: use a long hash, and a cryptographic one if others can write the files.
