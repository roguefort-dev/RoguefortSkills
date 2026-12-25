# Renamed files paired

Problem: After a change of a folder tree some files are missing and others are new; find for each new file the missing one that it came from.

Search words: rename detection, content hash, git, diff

## Versions

- **A**: for each pair of files the lines of both are put into tables and the common ones are counted
- **B** `postgresql-115`: the table of a file is made once and used for all its pairs
- **C** `kafka-011`: the line hashes of a file are sorted once, and a pair is compared by walking along both lists
- **D** `kafka-011` + `redis-038`: the same, and a pair whose sizes alone rule it out is left out
- **E** `kafka-011` + `redis-038` + `meshopt-007`: files with equal content hashes are paired first
- **F** `kafka-011` + `redis-038` + `meshopt-007` + `sqlite-086`: then a missing file with the same base name is tried first, and only the rest is compared with all. Not if each new file must get the missing file that is most alike.

## Go straight to

- shape: most files have contents of their own; hits: half of them moved unchanged: **F** (`kafka-011` + `redis-038` + `meshopt-007` + `sqlite-086`). Gain over A 45-75x, B 2.3-3.9x, C 2.5-4.2x, D 1.76-2.9x, E 1.11-1.42x.
  - If each new file must get the missing file that is most alike: **E** (`kafka-011` + `redis-038` + `meshopt-007`). Gain over A 40-53x, B 2.0-2.8x, C 2.2-3.0x, D 1.58-2.0x.
- shape: all files are versions of one text; hits: half of them moved unchanged: **F** (`kafka-011` + `redis-038` + `meshopt-007` + `sqlite-086`). Gain over A 45x, B 2.5-2.6x, C 2.6-2.7x, D 2.5-2.6x, E 1.71-1.76x.
  - If each new file must get the missing file that is most alike: **E** (`kafka-011` + `redis-038` + `meshopt-007`). Gain over A 26x, B 1.48-1.49x, C 1.51x, D 1.48-1.49x.
- Anything else: **E** (`kafka-011` + `redis-038` + `meshopt-007`), the best over all measured cases without special needs. Gain over A 26-53x.

## Notes

- See the path `renamed-files-each-used-once` if a missing file may be the source of one new file only.
- See the path `pairs-held-by-several-rows` to find pairs of numbers that stand in several lists.
- See the path `renamed-files-in-a-merge` if the names matter only where another version changed the file.
- The hash of each content existed before, as in Git; making it was not timed.
- Equal hashes of lines count as equal lines. If strangers choose the files, use a hash that cannot be steered.
- In all runs half of the files had moved unchanged. Without such files E saves nothing over D.
- Not exactly the same result: within the partner that is chosen: F takes a missing file with the same base name if the contents are at least three quarters alike, even if another one is more alike.
