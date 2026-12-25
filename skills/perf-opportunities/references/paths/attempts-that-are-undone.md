# Attempts that are undone

Problem: A parser tries a reading, reports errors into a list, and takes the attempt back with all its errors if it fails.

Search words: rollback, backtracking, checkpoint, speculative

## Versions

- **A**: the list of errors is copied before each attempt and put back; texts are formatted at once
- **B** `luajit-116`: only the length is noted, and the list is cut back to it; texts are formatted at once
- **C** `oxc-018`: the list is copied, but it holds codes and numbers; the text is made when it is shown
- **D** `luajit-116` + `oxc-018`: the list is cut back, and it holds codes
- **E** `oxc-018`: each attempt has its own list of codes, which is joined to the main one if the attempt succeeds

## Go straight to

- size: any: **D** (`luajit-116` + `oxc-018`). Gain over A 3.7-648x, B 0.97-16x, C 0.98-19x, E 1.01-6.2x.

## Notes

- The list may only grow during an attempt: if older errors are changed or removed, cutting it back is not enough.
- What an error points to (names, places) must still be there when its text is made.
- If other tables hold places in this list, cut them back too.
