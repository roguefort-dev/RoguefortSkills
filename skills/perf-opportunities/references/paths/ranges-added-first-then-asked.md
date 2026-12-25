# Ranges added first then asked

Problem: Add separate ranges in any order, then ask which range holds a number, then throw everything away.

Search words: arena, interval, bump allocator

## Versions

- **A**: a sorted linked list; it is walked for each new range that does not follow the last one, and for each question
- **B** `rocksdb-004`: the sorted list while ranges are added; then the addresses of its entries go to an array for binary search
- **C** `rocksdb-004`: the same, the array holds whole entries
- **D** `rocksdb-004`: the ranges are appended to an array, which is sorted once, then binary search
- **E** `rocksdb-004` + `golang-072`: the array sorted once, and a table that names the first range for each piece of the number space, 2 to 4 pieces for each range
- **F**: a tree that stays sorted

## Go straight to

- use: about one question for each range: **D** (`rocksdb-004`). Gain over A 2.5-160x, B 2.7-37x, C 2.7-37x, E 0.95-1.69x, F 1.19-3.2x.
- use: about 50 questions for each range: **E** (`rocksdb-004` + `golang-072`). Gain over A 3.0-940x, B 1.63-9.7x, C 1.53-8.6x, D 1.28-3.2x, F 3.2-9.6x.
- Anything else: **E** (`rocksdb-004` + `golang-072`), the best over all measured cases without special needs. Gain over A 1.62-940x.

## Notes

- See the path `range-that-holds-an-address` if the ranges are there already and stay.
- The table is small only if no part of the number space holds most of the ranges; else many of them share a piece and are walked. Test before that the number does not lie behind the end of the table.
- If ranges and questions come mixed, the array has to be sorted again and again: take the tree.
