# State changed and put back

Problem: A search changes a state on the way down and must have the old state again on the way back.

Search words: undo, backtracking, make/unmake, chess

## Versions

- **A**: each change is taken back by the reverse computation; the largest item is searched again only if it was the one that changed
- **B** `stockfish-020`: the values that are derived from the items stand in a record for each level; on the way back the old record is used again
- **C** `stockfish-020` + `luajit-014`: the same, but the field that never changes at a level is written once, before the search
- **D**: the whole state is copied for each level
- **E** `mgba-128`: the state is copied for each level, but of the list only the part in use
- **F** `x264-072`: the items are copied; the steps so far are a tree with a link to the step before
- **G** `jpegturbo-009` + `luajit-116`: each old value is written to a log before the change; on the way back the log is read backwards

## Go straight to

- size: any: **B** (`stockfish-020`). Gain over A 1.40-1.48x, C 0.99-1.01x, D 1.49-1.57x, E 1.38-1.46x, F 1.29-1.33x, G 1.45-1.51x.

## Notes

- See the path `limits-passed-down-a-tree` if each node of a tree needs the range that is still possible for each key.
- B and C are equally fast: writing a constant field once more costs nothing here.
- B to G keep a record or a log entry with derived values for each level, A only the change itself. Without a limit for the depth a deep search must not write past the last record.
- Measured with 64 items of two bytes and around 6 and 60 levels. With a larger state D copies more for each level.
