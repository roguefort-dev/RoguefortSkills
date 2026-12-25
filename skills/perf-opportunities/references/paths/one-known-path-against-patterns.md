# One known path against patterns

Problem: Tell whether one known file belongs to the files of a few patterns.

Search words: regex, glob, set membership

## Versions

- **A**: all files that match are collected by a walk of the tree, then the path is searched among them
- **B** `sqlite-013`: the same, but the walk leaves out folders in which nothing can match
- **C**: the matching files are collected once and kept in a hash set. Not if files come and go between the questions. Takes more memory.
- **D**: the text of the path is compared with the patterns, which are cut into names for each question
- **E** `nats-078` + `varnish-093`: the same, but the patterns are cut into names once and kept

## Go straight to

- size: any: **C**. Gain over A 79329-144817x, B 1576-99698x, D 15-37x, E 7.6-11x.
  - If files come and go between the questions: **E** (`nats-078` + `varnish-093`). Gain over A 9022-12786x, B 146-13042x, D 1.99-3.6x.

## Notes

- See the path `folders-walked-for-a-pattern` if the files have to be found first.
- See the path `parameter-by-name` if the pattern is found and its parameters are to be read.
- The file must exist: D and E look only at the text of the path.
- The time to collect the files once for C is not part of the measured time.
- The hash set was timed with a cheap hash. A hash that resists chosen keys is slower.
