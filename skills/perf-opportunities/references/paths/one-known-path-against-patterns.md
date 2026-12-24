# One known path against patterns

Problem: Tell whether one known file belongs to the files of a few patterns.

## Versions

- **A**: all files that match are collected by a walk of the tree, then the path is searched among them
- **B** `sqlite-013`: the same, but the walk leaves out folders in which nothing can match
- **C**: the matching files are collected once and kept in a hash set. Not if files come and go between the questions. Takes more memory.
- **D**: the text of the path is compared with the patterns, which are cut into names for each question
- **E** `nats-078` + `varnish-093`: the same, but the patterns are cut into names once and kept

## Go straight to

- size: any: **C**. Gain over A 52473-57735x, B 674-54909x, D 8.4-15x, E 4.1-4.5x.
  - If files come and go between the questions: **E** (`nats-078` + `varnish-093`). Gain over A 12410-13157x, B 149-13186x, D 2.0-3.3x.

## Notes

- See the path `folders-walked-for-a-pattern` if the files have to be found first.
- The file must exist: D and E look only at the text of the path.
- The time to collect the files once for C is not part of the measured time.
