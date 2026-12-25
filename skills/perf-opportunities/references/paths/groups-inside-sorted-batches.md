# Groups inside sorted batches

Problem: For each row of a stream that is sorted by group, give the largest value of its group; the rows come in batches.

Search words: window function, group by

## Versions

- **A**: a state with a buffer of rows for each group, found through a table
- **B**: a new state for each group, without a table
- **C** `questdb-010`: one running group whose buffer is used again
- **D** `datafusion-026`: groups that end inside the batch are computed where they lie; only the last, open one is copied into a state

## Go straight to

- shape: nearly every row is a group of its own: **C** (`questdb-010`). Gain over A 30-34x, B 27-30x, D 1.22-1.48x.
- shape: groups of about 4 rows or more: **D** (`datafusion-026`). Gain over A 3.8-8.5x, B 1.68-7.2x, C 1.12-1.70x.
- Anything else: **D** (`datafusion-026`), the best over all measured cases without special needs. Gain over A 3.8-25x.
