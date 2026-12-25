# Parent for each nearly equal row

Problem: Choose for each row of a table a full row that it differs from in a few entries only, and store the differences.

Search words: memcmp, prototype, clustering

## Versions

- **A**: each row is compared with all full rows, and the one with the fewest differences wins
- **B** `haproxy-041`: the builder of the table knows which row a new one was copied from; this row, or the next full one on that way, is taken

## Go straight to

- size: a table for a few dozen short strings: **A**. Gain over B 0.93x.
- size: a table for hundreds or thousands of strings: **B** (`haproxy-041`). Gain over A 1.80-7.1x.
- Anything else: **B** (`haproxy-041`), the best over all measured cases without special needs. Gain over A 1.07-7.1x.

## Notes

- See the path `rows-that-are-nearly-equal` to read such a table.
- A row that differs from its parent in too many entries stays a full row in both versions.
- Not exactly the same result: within a few percent of the size of the table; every row can be rebuilt exactly.
