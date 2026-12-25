# Join table from the smaller side

Problem: Find all pairs of equal keys of two unsorted lists with a hash table.

Search words: hash join

## Versions

- **A**: the table is always built from the left list
- **B** `duckdb-030`: the lengths are compared, and the table is built from the shorter list. Not if the pairs must come in the order of the right list.

## Go straight to

- size: the left list is ten times as long as the right one, or more: **B** (`duckdb-030`). Gain over A 1.39-1.47x.
  - If the pairs must come in the order of the right list: **A**.
- size: the left list is no longer than the right one: **A**. Gain over B 0.99-1.03x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `joins-in-a-row-with-filters` for filters in front of joins that drop many rows.
