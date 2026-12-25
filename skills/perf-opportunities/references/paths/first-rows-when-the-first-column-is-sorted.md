# First rows when the first column is sorted

Problem: Give the first 100 rows by day and time of a million rows that already arrive in the order of their days.

Search words: partial sort, prefix sort, top-k, incremental sort

## Versions

- **A**: all rows are sorted, and the first 100 are kept
- **B**: a heap with the best 100 rows goes over all rows
- **C** `pebble-015` + `sqlite-019`: the same heap; it stops at the end of a batch of 1,024 rows if the last row there belongs to a later day than all rows in the heap
- **D** `sqlite-019`: whole days are sorted one after the other until 100 rows are there

## Go straight to

- shape: up to 10 rows for each day: **D** (`sqlite-019`). Gain over A 2863-61392x, B 2127-2645x, C 5.5-6.4x.
- shape: 1,000 rows for each day or more, or a single day: **C** (`pebble-015` + `sqlite-019`). Gain over A 26-2288x, B 1.00-89x, D 1.75-24x.
- Anything else: **D** (`sqlite-019`), the best over all measured cases without special needs. Gain over A 1.09-61392x.

## Notes

- See the path `sort-with-a-sorted-first-column` if all rows are wanted.
- See the path `first-few-rows-of-each-group` if the first rows of every day are wanted.
- See the path `page-out-of-a-sorted-list` if the rows arrive in no order that helps.
- With one single day C reads everything, as B does. D then sorts everything.
- The rows must rise by day over all batches. C and D never see a row that comes too late. No time occurred twice within a day here.
- In a program that reads its rows from a file, C and D also save the reading of the rest. That is not in the times.
- Not exactly the same result: within the choice and the order among rows with the same day and time.
