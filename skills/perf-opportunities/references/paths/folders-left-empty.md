# Folders left empty

Problem: Files were removed; remove each folder that is empty now, and its parents as long as they are empty too.

Search words: rmdir, directory, bottom-up, system call, git

## Versions

- **A**: for each folder that lost a file: test, remove, go on with the parent
- **B** `box2d-001`: the folders stand in an ordered set; the last one is taken, so that children come before parents, and the parent of a removed one is put in
- **C** `box2d-001`: all parents are added first; one list, sorted once and gone through from the end
- **D** `kafka-044` + `box2d-001` + `libdeflate-005`: folders have numbers, parents smaller ones, and a count of what is inside; one sweep from the last to the first. Not if folders that were empty before must stay. Not if folders are only known by their paths.
- **E** `kafka-044`: the same numbers and counts; when a count falls to zero, the parent is handled at once. Not if folders are only known by their paths.

## Go straight to

- use: the tree and its counts lie in memory: **D** (`kafka-044` + `box2d-001` + `libdeflate-005`). Gain over A 117-301x, B 218-657x, C 365-1502x, E 1.48-2.8x.
  - If folders that were empty before must stay: **E** (`kafka-044`). Gain over A 71-134x, B 133-255x, C 222-663x.
    - If folders are only known by their paths: **A**. Gain over B 1.76-2.2x, C 2.9-5.0x.
- use: each test lists a folder on a disk (fewest tests): **B** (`box2d-001`). Gain over A 1.62-1.83x, C 1.00-1.04x, D 1.00-1.05x, E 1.62-1.83x.

## Notes

- See the path `value-of-a-graph-with-shared-parts` if a value is computed from all parts below a node.
- D goes over all folders of the tree.
- On a disk, use a call that removes only empty folders, in case a file is made after the test. A folder that is already gone counts as not empty.
