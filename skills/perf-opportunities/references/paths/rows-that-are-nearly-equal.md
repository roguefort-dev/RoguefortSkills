# Rows that are nearly equal

Problem: Walk through texts with a table that has a row for each state and an entry for each class of bytes; most rows differ from another row in a few entries only.

Search words: sparse row, default transition, state table, json schema

## Versions

- **A**: every state has a full row
- **B** `vectorscan-095`: a state with at most 8 differences is a small record of these entries and the number of a full row; all 8 are compared at once, and the full row is read if none fits
- **C** `vectorscan-095` + `haproxy-041`: the same, but the full row is the one that the builder of the table names, and not the best of all
- **D** `duckdb-116`: full rows, and four texts take a step in turns, so that their waits for memory overlap. Not if there is only one text to walk through at a time.
- **E** `duckdb-116` + `vectorscan-095`: records of differences, and four texts take a step in turns. Not if there is only one text to walk through at a time.

## Go straight to

- use: one text after the other: **A**. Gain over B 1.15-3.0x, C 1.15-3.1x.
- use: several texts wait at the same time: **D** (`duckdb-116`). Gain over A 1.82-3.5x, B 3.0-7.8x, E 2.0-5.8x.
  - If there is only one text to walk through at a time: **A**. Gain over B 1.61-3.0x.
- use: the size of the table counts (fewest KB): **B** (`vectorscan-095`). Gain over A 2.3-4.5x, C 1.00-1.06x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `parent-for-each-nearly-equal-row` to choose the full row for each record.
- See the path `long-chains-of-states` if most states have one way forward only.
- The records save space, not time. Keep full rows for the states that see most of the bytes.
- Only full rows may be named by a record, or a step can turn into a walk along a chain.
- A row of 256 entries instead of one for each class of bytes makes the table many times larger; it was counted, not timed.
- D and E find the matches of the four texts mixed together.
- The number that fills the unused entries of a record must be one that no class of bytes has.
