# Any entry taken until none is left

Problem: Take any entry out of a table, again and again, until it is empty.

Search words: drain, iterate, hash table, bit scan

## Versions

- **A**: looks for the first filled slot from the front every time
- **B** `rocksdb-002`: starts where the last search ended
- **C** `rocksdb-002`: starts at a random slot
- **D** `folly-003`: remembers the lowest slot that can be filled
- **E** `jemalloc-002`: one bit for each slot, with a summary level
- **F** `haproxy-012`: a list of the filled slots; the last one is taken
- **G** `entt-049`: packed list with the place of each entry, taken in random order

## Go straight to

- size: any: **F** (`haproxy-012`). Gain over A 84-2159x, B 0.94-17x, C 17-147x, D 1.20-1232x, E 1.93-12x, G 2.1-3.4x.

## Notes

- See the path `few-records-for-many-numbers` if the entries are found by number and looped over, not only taken out.
- Without room for the list, a remembered place (`rocksdb-002`) is the smallest change; it is as fast in tables of about 1,000 slots.
- The list (F) is right only if entries leave the table in no other way; if one can also be removed by its slot, take G, which knows the place of each.
- Not exactly the same result: within the order: every entry is taken once, but which one comes first differs.
