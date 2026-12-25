# Changes grouped by file

Problem: Make a list of versions for each file out of the changes of all versions.

Search words: csr, counting sort, git, inverted

## Versions

- **A**: a growing list for each file
- **B** `meshopt-078`: the changes of each file are counted; sums of the counts give each file its place in one array

## Go straight to

- size: any: **B** (`meshopt-078`). Gain over A 3.4-3.5x.

## Notes

- See the path `last-change-of-every-file` if only the last version of each file is wanted.
- B needs all changes at hand and files numbered from zero. The lists of A can grow with later versions.
