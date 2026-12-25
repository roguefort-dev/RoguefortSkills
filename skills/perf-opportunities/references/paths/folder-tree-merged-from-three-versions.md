# Folder tree merged from three versions

Problem: Merge two changed versions of a folder tree with their common ancestor.

Search words: three-way merge, merkle, subtree, tree diff

## Versions

- **A**: down to every file; the three hashes are compared there
- **B** `polars-046`: the three hashes of a folder are compared first; if one side is unchanged, or both are equal, the whole folder is taken. Not if a list of all files is needed at the end.
- **C** `polars-046`: the same, then the list of all files is made from the folders that were taken

## Go straight to

- rate: any share of the files changed: **B** (`polars-046`). Gain over A 47-146x, C 43-134x.
  - If a list of all files is needed at the end: **A**. Gain over C 0.91-0.99x.

## Notes

- See the path `renamed-files-in-a-merge` if a file is missing in one version because it was renamed.
- See the path `files-that-differ-between-folder-trees` if only a list of the changed files is wanted, not a merged tree.
- Each folder needs a stored hash of all that is below it, wide enough that equal hashes can be taken as equal folders.
- The measured trees have the same names in all three versions.
