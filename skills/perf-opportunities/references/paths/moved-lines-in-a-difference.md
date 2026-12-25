# Moved lines in a difference

Problem: Find blocks of inserted lines that also occur, in the same order, among the deleted lines.

Search words: move detection

## Versions

- **A**: each line is looked up in a table of the deleted lines, and those places are kept that continue the block
- **B**: the same, and the two sorted lists of places are walked together
- **C** `lz4-004`: only the line behind each place that is still in play is compared; the table is asked at the start of a block
- **D** `lz4-004` + `curl-015`: the same, with a number for each different line, so that a comparison is one of numbers. Not if equal lines do not have the same number yet.
- **E** `lz4-004` + `curl-015`: the same, and a loop of its own as soon as a single place is left. Not if equal lines do not have the same number yet.

## Go straight to

- size: any: **E** (`lz4-004` + `curl-015`). Gain over A 34-121x, B 6.9-13x, C 1.29-5.7x, D 0.91-1.60x.
  - If equal lines do not have the same number yet: **C** (`lz4-004`). Gain over A 6.8-79x, B 2.3-5.4x.

## Notes

- The numbers for the lines and the table are made before; that time is not in the numbers. A comparison of texts often has the numbers already.
