# Any entry taken until none is left

Problem: Take any entry out of a table, again and again, until it is empty.

## Versions

- **A**: looks for the first filled slot from the front every time
- **B** `rocksdb-002`: starts where the last search ended
- **C**: starts at a random slot
- **D** `folly-003`: remembers the lowest slot that can be filled
- **E** `jemalloc-002`: one bit for each slot, with a summary level
- **F** `haproxy-012`: a list of the filled slots; the last one is taken
- **G** `entt-049`: packed list with the place of each entry, taken in random order

## Go straight to

- any case: **F** (`haproxy-012`). Faster than A 78-1814x, B 0.94-15x, C 17-112x, D 1.19-1037x, E 1.75-10x, G 1.66-3.6x.

## Notes

- Without room for the list, a remembered place (`rocksdb-002`) is the smallest change; it is as fast in tables of about 1,000 slots.
