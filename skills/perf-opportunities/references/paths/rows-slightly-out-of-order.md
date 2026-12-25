# Rows slightly out of order

Problem: Keep rows sorted by time while they arrive in batches in which some rows are late; rows of the same time stay in the order in which they came.

Search words: insertion, time series, late data

## Versions

- **A**: each batch is merged with all stored rows into a new array
- **B** `croaring-076`: the place of the first late row is found, the rows behind it move back inside the array, and the batch is merged in front of them
- **C** `folly-007`: each row is put at the end and moved back over the later ones, one step at a time
- **D** `rocksdb-004`: rows are only put at the end; a read sorts the array first if something came since the last read
- **E** `tigerbeetle-004`: each batch is sorted into a run of its own, or continues the last run; a read merges the runs in pairs into one array
- **F** `questdb-032`: the newest 4,000 rows are held in a small sorted area beside the rest; each batch is merged with the area only. Not if readers need all rows in one array.
- **G** `questdb-032`: the same, but a full area is cut to a third, so that most batches do not touch the rest. Not if readers need all rows in one array.
- **H** `questdb-033`: the rows lie in several sorted parts; the unchanged beginning of a part stays, its end becomes a part of its own. Not if readers need all rows in one array.

## Go straight to

- order: no row is late; size: batches of 100; use: one read at the end: **D** (`rocksdb-004`). Gain over A 564-578x, B 1.49-1.50x, C 1.40x, E 1.06-1.09x, F 11-12x, G 7.8-8.0x, H 2.3x.
- order: no row is late; size: batches of 1,000; use: one read at the end: **H** (`questdb-033`). Gain over A 65-68x, B 1.35-1.43x, C 1.57-1.58x, D 1.24x, E 1.26-1.28x, F 2.6x, G 1.94-1.97x.
  - If readers need all rows in one array: **D** (`rocksdb-004`). Gain over A 53-54x, B 1.09-1.15x, C 1.27x, E 1.01-1.03x.
- order: rows late by up to 50 places; use: one read at the end, or one after every ten batches: **C** (`folly-007`). Gain over A 11-144x, B 1.04-1.12x, D 1.46-1.57x, E 1.47-5.1x, F 1.28-3.5x, G 1.16-2.6x, H 1.02-1.61x.
- order: rows late by up to 2,000 places, or one batch in 50 has rows from anywhere; size: batches of 100; use: one read at the end: **D** (`rocksdb-004`). Gain over A 93-96x, B 1.24-1.47x, C 2.7-7.3x, E 1.23-1.66x, F 2.5-4.9x, G 1.85-4.2x, H 1.56-2.2x.
- order: rows late by up to 2,000 places, or one batch in 50 has rows from anywhere; size: batches of 1,000; use: one read at the end: **B** (`croaring-076`). Gain over A 11-12x, C 4.0-8.2x, D 1.11-1.24x, E 1.20-1.35x, F 1.15-1.49x, G 1.05-1.34x, H 0.91-0.96x.
- Anything else: **B** (`croaring-076`), the best over all measured cases without special needs. Gain over A 11-386x.

## Notes

- See the path `rows-rewritten-by-late-rows` if the rows are kept in files and each rewritten row counts.
- See the path `add-a-batch-to-a-sorted-list` if equal entries are kept once.
- See the path `linked-list-in-order` to sort one linked list that is nearly in order.
- See the path `sort-partly-ordered` if one whole column is to be sorted once.
- See the path `list-that-changed-a-little` if the items stay the same and only their keys change a little.
- Measured with 200,000 rows of 16 bytes in memory.
- C moves every row that is later than the new one: a row from far back in a large table costs as much as a copy of the table.
- D sorts everything at each read. If reads come between the batches, take B or C.
- B and C change the array in place, so nobody may read it meanwhile.
- Where one batch in 50 had rows from anywhere, the other rows were late by up to 50 places.
