# Sort a column in parts

Problem: Give the row numbers of a column of 64-bit whole numbers in sorted order; the column lies in several parts of uneven length. Equal values keep the order of their rows.

Search words: argsort, k-way merge, chunked array, radix sort

## Versions

- **A**: row numbers are sorted; each comparison walks over the parts to find both rows
- **B**: the same; each comparison finds the part with a binary search
- **C** `netty-008`: the same; each side of the comparison tries the part it used last, then the binary search
- **D** `duckdb-096`: the parts are joined to one array first; then the row numbers are sorted, and a comparison reads that array
- **E** `highway-006`: value and row number of all rows go into one number of 128 bits each, and these are sorted
- **F**: each part is sorted alone; then the parts are merged in pairs, round after round, with a binary search for each value that is read
- **G** `netty-008`: the same; the part used last is tried first
- **H**: the same; part and row are packed into one 32-bit number for the merge, so nothing is searched
- **I** `sqlite-007`: each part is sorted as numbers of 128 bits made of value and row; then all parts are merged at once with a heap of their first items

## Go straight to

- size: 20,000 rows: **D** (`duckdb-096`). Gain over A 1.45-75x, B 3.3-24x, C 3.8-17x, E 0.91-3.3x, F 1.05-19x, G 1.06-20x, H 1.12-6.5x, I 0.94-5.2x.
- size: 300,000 rows or more; order: random: **E** (`highway-006`). Gain over B 3.5-24x, C 4.2-17x, D 1.06-2.9x, F 1.16-11x, G 1.16-11x, H 1.18-4.0x, I 1.07-2.3x.
- Anything else: **D** (`duckdb-096`), the best over all measured cases without special needs. Gain over A 1.45-75x.

## Notes

- See the path `lists-of-rows-from-a-column-in-parts` if the values of given rows are fetched and nothing is sorted.
- See the path `sort-by-many-number-columns` if the order depends on several columns.
- See the path `sort-partly-ordered` if the column is in one piece and may be partly in order already.
- With one single part D copies nothing.
- E needs 16 bytes for each row while it sorts, D a copy of the column. I needs the 16 bytes too.
- H has room for 256 parts and about 16 million rows in a part.
- With only 50 different values D is far ahead of E, since the library sort of D saves work on equal values and in E no two numbers are equal.
