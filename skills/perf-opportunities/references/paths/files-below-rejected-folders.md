# Files below rejected folders

Problem: List the files that pass a filter on their folder values (year, month, day, shop).

Search words: partition pruning, glob, object store

## Versions

- **A**: the filter is tested for each file
- **B**: the filter is tested only if the folder differs from that of the file before. Not if the files do not stand in the order of their folders.
- **C** `arrow-024`: folders and files stand in one list in the order of the tree, each folder with the place where its part ends; a rejected folder is jumped over. Not if the files do not stand in the order of their folders.
- **D** `arrow-024`: the list holds only folders, each with the range of its files; a passed folder adds its range. Not if the files do not stand in the order of their folders.

## Go straight to

- size: 1 file in a folder; hits: the filter rejects whole upper folders: **C** (`arrow-024`). Gain over A 19-748x, B 28-1245x, D 0.91-1.26x.
  - If the files do not stand in the order of their folders: **A**.
- size: 1 file in a folder; hits: no upper folder is rejected: **A**. Gain over B 1.55-1.99x, C 1.18-1.50x, D 1.05-1.92x.
- size: 10 or more files in a folder: **D** (`arrow-024`). Gain over A 4.4-716x, B 3.8-562x, C 1.82-22x.
  - If the files do not stand in the order of their folders: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- At an upper folder some values are not known yet: the test must let the folder pass if they could still fit.
