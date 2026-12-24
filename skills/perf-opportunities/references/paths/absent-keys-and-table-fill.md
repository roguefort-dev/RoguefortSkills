# Absent keys and table fill

Problem: Look up fixed-size keys in an open-addressing hash table when many of the keys are not in it.

## Versions

- **A**: slots probed one after the other, table doubles only when 7/8 full
- **B** `velox-002`: the same probing, but the table doubles at about 70% full
- **C** `velox-002`: the same probing, never more than half full
- **D** `clickhouse-065`: entries kept in the order of their hash, so a miss stops early; still 7/8 full
- **E** `abseil-081`: a byte of the hash for each slot, compared 8 or 16 at a time; up to 7/8 full
- **F** `abseil-081` + `velox-002`: the same bytes, and the table doubles at about 70% full

## Go straight to

- table fits the caches (up to about 65,000 keys): **F** (`abseil-081` + `velox-002`). Faster than A 1.18-13x, B 1.07-3.9x, C 0.94-3.9x, D 1.12-5.4x, E 0.99-7.5x.
- table far larger than the caches, most keys absent: **F** (`abseil-081` + `velox-002`). Faster than A 2.9-8.9x, B 1.23-3.5x, C 0.92-1.78x, D 1.63-5.0x, E 0.99-2.3x.
- table far larger than the caches, most keys present: **C** (`velox-002`). Faster than A 1.67-3.0x, B 1.03-1.73x, D 1.48-5.3x, E 1.7-2.0x, F 1.63-1.98x. The byte array costs a second cache miss for each hit.

## Notes

- What counts is how full the table really is: a table that doubles at 7/8 may be less than half full for the number of keys at hand, and then only the byte array gains.
- Doubling earlier takes up to twice the memory for each key.
