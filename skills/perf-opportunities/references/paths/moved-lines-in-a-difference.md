# Moved lines in a difference

Problem: Find blocks of inserted lines that also occur, in the same order, among the deleted lines.

## Versions

- **A**: each line is looked up in a table of the deleted lines, and those places are kept that continue the block
- **B**: the same, and the two sorted lists of places are walked together
- **C** `lz4-004`: only the line behind each place that is still in play is compared; the table is asked at the start of a block
- **D** `lz4-004` + `curl-015`: the same, with a number for each different line, so that a comparison is one of numbers. Not if equal lines do not have the same number yet.
- **E** `lz4-004` + `curl-015`: the same, and a loop of its own as soon as a single place is left. Not if equal lines do not have the same number yet.

## Go straight to

- size: any: **E** (`lz4-004` + `curl-015`). Gain over A 40-141x, B 7.6-14x, C 1.44-5.8x, D 0.89-1.68x. Slower than D in "97% common lines" (compiled with AVX-512).
  - If equal lines do not have the same number yet: **C** (`lz4-004`). Gain over A 6.9-98x, B 2.3-5.5x.

## Notes

- The numbers for the lines and the table are made before; that time is not in the numbers. A comparison of texts often has the numbers already.
