# Names outside excluded prefixes

Problem: List the names of a sorted table that begin with none of some excluded prefixes.

Search words: range scan, seek

## Versions

- **A**: each name is compared with each prefix
- **B**: the prefixes are sorted; for each name the right one is found by halving
- **C** `re2-032`: names and prefixes are walked side by side; only the next prefix is compared
- **D** `pebble-008`: each folder is tested once, and the answer holds for all names in it
- **E** `pebble-008`: the end of each excluded range is searched in the table, and the walk jumps over it
- **F** `nats-008`: a tree of the parts of the names; excluded branches are not entered. Takes more memory.

## Go straight to

- size: any: **E** (`pebble-008`). Gain over A 24-1381x, B 38-3198x, C 5.9-628x, D 14-1687x, F 5.2-67x.

## Notes

- See the path `names-that-begin-with-wanted-prefixes` if the prefixes say what is wanted.
- The table must be sorted by bytes, and no prefix may lie inside another one: drop such prefixes first.
- Decide whether a prefix ends at the end of a folder name: "ab" must not exclude "abc/x" by accident.
- The tree is made before; that time is not in the numbers.
- The result measured here is a list of places in the table. Where each name is copied out, that work is the same in all versions, and the gains are smaller.
