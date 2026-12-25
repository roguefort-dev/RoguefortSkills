# Entity moved to another table

Problem: Move an entity with its components to the table for its new set of components; each table has a column for each component.

Search words: archetype, ecs, swap-remove

## Versions

- **A**: the target table is looked up by its list of components; each column is searched from the front of the sorted list; a value goes through a scratch record, and each column has its own length
- **B** `bevy-044`: the step from table to table is remembered with the added or removed component
- **C** `bevy-044` + `redis-018`: the same, and both sorted column lists are walked together
- **D** `bevy-044` + `redis-018` + `bevy-081`: also, each value is copied straight to its new row
- **E** `bevy-044` + `redis-018` + `bevy-081` + `bevy-082`: also, all columns of a table share one length and one capacity
- **F** `bevy-044` + `bevy-081` + `bevy-082`: the same as E, but each column is searched from the front of the sorted list
- **G** `bevy-044` + `bevy-081` + `bevy-082`: the same as E, but each column is found by a binary search
- **H** `bevy-044` + `bevy-081` + `bevy-082`: the same as E, but the pairs of columns to copy are kept with the remembered step

## Go straight to

- size: any: **H** (`bevy-044` + `bevy-081` + `bevy-082`). Gain over A 2.1-3.9x, B 1.10-2.8x, C 1.10-1.50x, D 0.92-1.17x, E 0.90-0.99x, F 0.93-2.2x, G 0.99-1.47x.

## Notes

- See the path `table-with-several-columns` if the question is how the columns of one table lie in memory.
- Remembered steps must go when a table is removed.
- The values are moved as plain bytes. A value that holds its own address needs a move of its own.
- The last row of the old table fills the gap, so the order of its rows changes in all versions.
