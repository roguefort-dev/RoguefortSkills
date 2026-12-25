# Table of each instance

Problem: Give each instance a table of 1,500 values that are the same in all instances and are decoded from packed bytes.

Search words: copy-on-write, reference count, decompress

## Versions

- **A**: the table is decoded for each instance
- **B** `zstd-065`: the table is decoded once, and each instance gets a copy
- **C** `re2-063`: one table that all instances share. Not if an instance changes its table.
- **D** `sqlite-040`: each instance has an empty table, and an entry is decoded when it is first used

## Go straight to

- hits: an instance uses few entries: **C** (`re2-063`). Gain over A 397-414x, B 11-13x, D 17-18x.
  - If an instance changes its table: **B** (`zstd-065`). Gain over A 33-35x, D 1.40-1.45x.
- hits: an instance uses the entries thousands of times: **C** (`re2-063`). Gain over A 4.4x, B 1.13x, D 2.8-3.1x.
  - If an instance changes its table: **B** (`zstd-065`). Gain over A 3.9x, D 2.4-2.7x.
- Anything else: **B** (`zstd-065`), the best over all measured cases without special needs. Gain over A 3.9-35x.

## Notes

- See the path `objects-made-at-every-start` if the table holds linked objects.
- D needs a value that no entry can have, as a mark for "not decoded yet".
