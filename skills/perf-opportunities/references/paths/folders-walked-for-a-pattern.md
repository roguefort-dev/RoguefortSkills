# Folders walked for a pattern

Problem: Collect all files of a tree that match one of a few patterns such as src/*/tests/*.py.

Search words: wildcard, glob, readdir, directory walk, pathspec

## Versions

- **A**: all folders are walked and each whole path is compared with each pattern
- **B** `sqlite-013`: a folder is left out if no pattern can match below it; whole paths are compared
- **C** `sqlite-013` + `nats-078`: the patterns are cut into names once; the walk carries along at which name each pattern stands, and ends where none is left

## Go straight to

- use: the tree lies in memory: **C** (`sqlite-013` + `nats-078`). Gain over A 9.9-1725x, B 9.3-20x.
- use: each folder is read from a disk (fewest folders): **B** (`sqlite-013`). Gain over A 1.00-111x, C 1.00x.

## Notes

- See the path `one-known-path-against-patterns` if the path is known and only has to be tested.
- See the path `names-under-any-number-of-folders` if a pattern holds "**", which stands for any number of folders.
- With a pattern that ends in **, such as src/**, A and B also take a file named src, C does not.
