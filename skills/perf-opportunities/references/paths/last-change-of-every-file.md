# Last change of every file

Problem: Show for each file of a folder the last version that changed it.

Search words: history, git log, tree diff

## Versions

- **A**: for each file, the versions are searched from the newest back until one has changed it
- **B**: the same, with a binary search in the sorted changes of each version
- **C** `mimalloc-007`: one walk from the newest version back; files without an answer wait in a hash table
- **D** `mimalloc-007` + `sqlite-061`: the same walk; the mark whether a file still waits stands in its own entry
- **E** `mimalloc-007` + `sqlite-061` + `polars-046`: the same walk; versions that did not touch the folder are left out
- **F**: one walk from the oldest version on; each change overwrites the one before
- **G** `meshopt-078`: a list of versions for each file is ready; its newest entry is the answer. Not if there are no lists of versions for each file that are kept up to date.
- **H** `meshopt-078`: the same lists, made for this one question

## Go straight to

- size: any: **G** (`meshopt-078`). Gain over A 419-49865x, B 292-34194x, C 92-28376x, D 22-13208x, E 49-14472x, F 411-46436x, H 1066-137352x.
  - If there are no lists of versions for each file that are kept up to date: **D** (`mimalloc-007` + `sqlite-061`). Gain over A 2.6-25x, B 1.84-18x, C 2.1-5.4x, E 1.10-3.2x, F 0.85-165x, H 2.4-488x. Slower than F in "folder of 20 files, all files, half never changed" (compiled with AVX-512).

## Notes

- See the path `changes-grouped-by-file` if the lists of G must be made first.
- See the path `versions-that-changed-a-path` if one path is asked for, and all versions that changed it.
- The versions lie in one line without branches.
- G does not contain the time to make its lists; H does. The lists need an entry for each new change. They pay after about three questions about folders with files that never changed again, and only after hundreds of questions if all files changed lately.
- D, E and F keep a mark for each file; two searches at the same time need marks of their own. E needs a list of the changed folders for each version.
