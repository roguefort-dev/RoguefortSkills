# Renamed files in a merge

Problem: In a merge find out which new file of one version is a file that is missing there, by comparing contents.

Search words: rename detection, content hash, git, basename

## Versions

- **A**: the content of every missing file is compared with every new one
- **B** `meshopt-007`: files with equal hashes are paired first, the rest is compared
- **C** `sqlite-044`: only missing files that the other side changed are looked at; for the others the answer is not used
- **D** `sqlite-044` + `meshopt-007`: only those files, equal hashes first

## Go straight to

- rate: some of the missing files were changed by the other side: **D** (`sqlite-044` + `meshopt-007`). Gain over A 6.8-252x, B 1.15-40x, C 2.5-3.4x.
- rate: all missing files were changed by the other side: **B** (`meshopt-007`). Gain over A 6.9x, C 6.9x, D 1.00x.
- Anything else: **D** (`sqlite-044` + `meshopt-007`), the best over all measured cases without special needs. Gain over A 6.8-252x.

## Notes

- See the path `folder-tree-merged-from-three-versions` if the names are the same in all versions.
- See the path `renamed-files-paired` if all renamed files are wanted.
- See the path `renamed-files-each-used-once` if the scores are there already and the best pairs must be chosen.
- A list of all renamed files cannot be made with C or D.
- The times are counted comparisons with an assumed cost for each. D tests first whether the name matters. If the pairs must be those of B, pair the equal hashes of all missing files first and leave names out after that.
- Not exactly the same result: within the choice among similar files: C and D can pair a file with a new one that A and B give to a missing file which C and D leave out.
