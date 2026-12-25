# Strings shared out among buckets

Problem: A filter for many strings has eight buckets and looks at the last four bytes; share the strings out so that few places pass the filter by chance.

Search words: teddy, cost model, balance, greedy, bin packing

## Versions

- **A**: equal shares, in any order
- **B**: equal shares after sorting by length
- **C**: equal shares after sorting by the last bytes
- **D** `vectorscan-003`: sorted by the length that the filter sees (up to four bytes), then by the last bytes; the cuts are chosen by a cost that grows with the number of strings in a bucket and falls with the length of its shortest one

## Go straight to

- order: text; size: about 40 strings, some of one to three bytes: **D** (`vectorscan-003`). Gain over A 3.4x, B 1.31-1.32x, C 2.4x.
- order: text; size: about 300 strings, or strings of four bytes or more: **C**. Gain over A 1.14-4.4x, B 0.95-2.9x, D 0.97-1.23x.
- order: random bytes; shape: some strings have one to three bytes: **D** (`vectorscan-003`). Gain over A 1.81-16x, B 1.37-9.0x, C 1.56-4.9x.
- Anything else: **D** (`vectorscan-003`), the best over all measured cases without special needs. Gain over A 1.14-16x.

## Notes

- See the path `best-split-of-a-list-by-a-costly-score` if the search for the cuts itself takes too long.
- See the path `many-strings-in-a-text` if the way of searching is still open.
- In a text the last bytes of the strings decide, since the bytes of a text are not equally frequent. The cost of D knows only lengths and numbers.
- Every version reports the same places; the shares change only the number of tests.
- If all strings have four bytes or more, D makes the same or nearly the same shares as C.
- Not exactly the same result: within the order of the reports at one place.
