# Item with use count in a locked table

Problem: Items with use counts stand in a table that several threads share; an item leaves the table when its last user is done.

Search words: reference count, intern, compare-and-swap

## Versions

- **A**: every copy and every release changes the count under the write lock of the table
- **B** `envoy-115`: the count is atomic; copies and releases take no lock, only the last release takes it to remove the item
- **C** `datafusion-109`: the count is atomic, but it is changed under the read lock
- **D** `rocksdb-161`: 16 tables chosen by the key, each with a write lock of its own

## Go straight to

- use: items stay in use for a long time: **B** (`envoy-115`). Gain over A 1.80-12x, C 1.93-5.4x, D 0.99-3.6x.
- use: items are made and removed all the time; threads: 1: **B** (`envoy-115`). Gain over A 1.26-1.30x, C 1.35-1.39x, D 1.26-1.30x.
- use: items are made and removed all the time; threads: 2 or more: **D** (`rocksdb-161`). Gain over A 2.8-10x, B 2.2-7.8x, C 3.2-13x.
- Anything else: **B** (`envoy-115`), the best over all measured cases without special needs. Gain over A 1.24-12x.

## Notes

- The last release has to look at the count again under the lock, since another thread may just have found the item.
