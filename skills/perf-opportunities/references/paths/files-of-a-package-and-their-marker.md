# Files of a package and their marker

Problem: Write the files of a package; a marker file, which says that the package is complete, must not exist before the others.

Search words: fsync, rename, durability

## Versions

- **A**: all files are written one after another, the marker in its place
- **B** `duckdb-121`: the files are written by several threads, and the marker after all of them have ended

## Go straight to

- size: about 200 files; threads: 8: **B** (`duckdb-121`). Gain over A 7.4x.

## Notes

- See the path `packages-fetched-and-unpacked` for fetching and unpacking many packages.
- Remove the marker first when the package is removed.
- Nothing was timed: the times come from a computed schedule. Assumed: 0.1 to 1.1 ms for each file, and 8 threads that do not hinder each other; a disk that takes one file at a time gains less.
