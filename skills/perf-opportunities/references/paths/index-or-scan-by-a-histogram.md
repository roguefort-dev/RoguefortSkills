# Index or scan by a histogram

Problem: Add up the rows of a range, through an index or with a scan of the whole table.

Search words: full scan, index scan, query plan, cost model, selectivity

## Versions

- **A**: always through the index
- **B**: always a scan, with a branch for each row
- **C** `sqlite-026`: a histogram tells the share of the rows; above a guessed limit of 5% it scans without a branch
- **D** `sqlite-026` + `sqlite-038`: the same, with the limit from measured costs of a step in the index and in the scan
- **E**: always a scan that adds without a branch: a row outside the range adds 0

## Go straight to

- rate: up to about a third of the rows: **A**. Gain over B 7.1-768x, C 1.05-6.9x, D 1.00-1.07x, E 1.55-1103x.
- rate: about half of the rows: **A**. Gain over B 6.0x, C 0.93-1.41x, D 1.01-1.02x, E 0.92-1.41x.
- rate: most rows: **E**. Gain over A 1.01-2.1x, B 1.24-4.6x, C 0.98-1.03x, D 1.00-1.15x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `first-rows-in-the-order-of-an-index` if only the first few rows are wanted.
- The limit is a property of the machine and the data: here all rows lie in memory. On a disk or with wide rows it lies far lower. Measure it where the program runs.
- A scan with a branch for each row takes longest at half of the rows, where the branch guesses wrong most often. Compare the index with a scan without that branch, or the limit comes out far too high.
- A histogram gets old: make it again when the table has changed much.
- If the range is known only when the program runs, take the histogram with the measured limit: it finds the right way at both ends.
