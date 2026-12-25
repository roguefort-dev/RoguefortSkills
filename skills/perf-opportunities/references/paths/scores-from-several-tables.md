# Scores from several tables

Problem: Give each candidate of a list a score that is the sum of entries from several tables.

Search words: move ordering, history, chess

## Versions

- **A**: the sum is kept in the record of the candidate, and all table indexes are computed again for each candidate
- **B** `dolphin-163` + `ffmpeg-142`: the sum is kept in a local variable and stored once
- **C** `dolphin-163` + `ffmpeg-142` + `cmsisdsp-015` + `mgba-017`: also: index parts and fields that are the same for all candidates are read before the loop
- **D** `dolphin-163` + `ffmpeg-142` + `cmsisdsp-015` + `mgba-017` + `opus-047`: also: the table holds values that are already multiplied by their weight. Not if the weights change while the program runs.
- **E** `dolphin-163` + `ffmpeg-142` + `cmsisdsp-015` + `mgba-017` + `opus-047` + `mesen2-007` + `dolphin-250`: also: a flag that is the same for all candidates selects one of two copies of the loop. Not if the weights change while the program runs.

## Go straight to

- size: 3 to 40 candidates in a list: **C** (`dolphin-163` + `ffmpeg-142` + `cmsisdsp-015` + `mgba-017`). Gain over A 1.24-1.82x, B 1.02-1.67x, D 0.96-0.99x, E 0.99-1.02x.

## Notes

- The timed code uses raw pointers, so the compiler must assume that a score and a table overlap. With slices, or `restrict` in C, it may do the step from A to C by itself.
- D and E took the time of C within a few percent: a multiplication and a branch that always goes the same way cost little here.
