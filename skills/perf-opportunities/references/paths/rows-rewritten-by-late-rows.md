# Rows rewritten by late rows

Problem: Sorted rows are kept in files while batches with some late rows arrive; write as few rows as possible a second time.

Search words: compaction, write amplification, time series, late data

## Versions

- **A**: each batch is merged with all stored rows into a new file
- **B** `questdb-033`: the unchanged beginning of a file stays, and its end is written as a file of its own together with the late rows. Not if readers need all rows in one file.
- **C** `croaring-076`: only the rows from the first changed one on are written again, at their place. Not if a written file must not be changed any more.
- **D** `tigerbeetle-004`: each batch is written as a sorted run of its own, or continues the last run; the runs are merged at the end. Not if readers need all rows in one file.
- **E** `questdb-032`: the newest 4,000 rows are held back in a sorted area and written when they are older than that. Not if the newest rows cannot be held in memory or in the log until they are old enough.
- **F** `questdb-032`: the same, but a full area is cut to a third, so that writes are fewer and larger. Not if the newest rows cannot be held in memory or in the log until they are old enough.

## Go straight to

- order: no row is late, or one batch in 50 has rows from anywhere (fewest rows): **E** (`questdb-032`). Gain over A 21-521x, B 1.50-7.7x, C 1.02-1.06x, D 1.03-3.4x, F 1.01-1.02x.
  - If the newest rows cannot be held in memory or in the log until they are old enough: **C** (`croaring-076`). Gain over A 20-501x, B 1.48-7.3x, D 1.00-3.2x.
    - If a written file must not be changed any more: **D** (`tigerbeetle-004`). Gain over A 6.3-501x, B 0.52-7.3x. Slower than B in "written rows for each row, batches of 1000, rows one batch in 50 from anywhere".
      - If readers need all rows in one file: **A**.
- order: rows late by up to 50 or 2,000 places in every batch (fewest rows): **E** (`questdb-032`). Gain over A 53-521x, B 2.9-18x, C 1.06-11x, D 8.3-11x, F 1.01x.
  - If the newest rows cannot be held in memory or in the log until they are old enough: **C** (`croaring-076`). Gain over A 26-427x, B 1.65-6.4x, D 1.07-9.4x.
    - If a written file must not be changed any more: **B** (`questdb-033`). Gain over A 13-67x, D 0.64-2.9x. Slower than D in "written rows for each row, batches of 100, rows late by up to 2,000".
      - If readers need all rows in one file: **A**.

## Notes

- See the path `rows-slightly-out-of-order` if the rows are kept in memory.
- Nothing was timed here: the rows written were counted.
- The area helps as long as no row is later than the area reaches. A row from further back means a merge with the whole file in E and F.
- Queries have to read the area too, and a confirmed row in it must be safe in a log.
- Where one batch in 50 had rows from anywhere, the other rows were late by up to 50 places.
