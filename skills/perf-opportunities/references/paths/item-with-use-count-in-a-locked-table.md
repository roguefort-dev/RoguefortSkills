# Item with use count in a locked table

Problem: Items with use counts stand in a table that several threads share; an item leaves the table when its last user is done.

## Versions

- **A**: every copy and every release changes the count under the write lock of the table
- **B** `envoy-115`: the count is atomic; copies and releases take no lock, only the last release takes it to remove the item
- **C** `datafusion-109`: the count is atomic, but it is changed under the read lock
- **D** `rocksdb-161`: 16 tables chosen by the key, each with a write lock of its own

## Go straight to

- use: items stay in use for a long time: **B** (`envoy-115`). Gain over A 2.0-14x, C 1.90-4.2x, D 0.96-4.0x.
- use: items are made and removed all the time; threads: 1: **B** (`envoy-115`). Gain over A 1.25-1.30x, C 1.34-1.36x, D 1.25-1.26x.
- use: items are made and removed all the time; threads: 2 or more: **D** (`rocksdb-161`). Gain over A 3.9-9.4x, B 3.0-7.1x, C 5.2-13x.
- Anything else: **B** (`envoy-115`), the best over all measured cases without special needs.

## Notes

- The last release has to look at the count again under the lock, since another thread may just have found the item.
