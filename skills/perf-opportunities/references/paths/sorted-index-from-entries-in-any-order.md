# Sorted index from entries in any order

Problem: Make an index in the order of the positions from entries that come in any order.

Search words: b-tree, packfile

## Versions

- **A**: the entries are put into a tree one by one, and the tree is the index
- **B** `rocksdb-004`: the tree is made first, then it is written out into two arrays
- **C** `duckstation-243`: the entries go into a list, which is sorted once and split into two arrays

## Go straight to

- size: any: **C** (`duckstation-243`). Gain over A 3.8-5.5x, B 3.8-5.7x.

## Notes

- See the path `last-entry-not-behind-an-address` for the look-ups afterwards.
- See the path `value-at-an-exact-position` for look-ups of exact positions afterwards.
- If a position comes twice, the tree keeps the last value. For C use a stable sort and keep the last of equal positions.
