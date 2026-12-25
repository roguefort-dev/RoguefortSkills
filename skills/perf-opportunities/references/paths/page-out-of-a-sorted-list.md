# Page out of a sorted list

Problem: Give one page of a list in sorted order, such as rows 20 to 40, the last 20 rows or only the first one; equal rows keep their order.

Search words: top-k, partial sort, quickselect

## Versions

- **A**: a stable sort of everything, then the page is cut out
- **B**: an unstable sort of everything with the row number as the last key
- **C** `redis-012`: a quicksort that goes on only in the parts that touch the page
- **D** `redis-012`: one selection for the end of the page and one for its start, then only the page is sorted
- **E** `sqlite-008`: a heap keeps the best rows up to the end of the page, counted from the nearer end of the list
- **F** `speexdsp-020`: a sorted list instead of the heap, up to 200 rows
- **G** `sqlite-008`: one loop remembers the best row so far; only for a single first or last row
- **H** `sqlite-008`: a loop finds only the smallest key, a second one the first place where it stands
- **I** `sqlite-008`: a loop finds only the largest key, a second one its last place

## Go straight to

- shape: only the first row: **H** (`sqlite-008`). Gain over A 22-456x, B 23-544x, C 7.9-183x, D 7.1-49x, E 1.83-10x, F 2.5-14x, G 0.92-4.3x.
- shape: only the last row: **I** (`sqlite-008`). Gain over A 21-450x, B 23-541x, C 7.9-181x, D 2.7-87x, E 2.6-74x, F 32-81x, G 1.13-13x.
- size: about a hundred rows; order: random, or many equal keys; shape: a page of 20 rows anywhere: **D** (`redis-012`). Gain over A 1.28-1.99x, B 1.43-2.1x, C 1.84-2.1x, E 2.2-3.1x, F 2.6-5.8x.
- size: thousands of rows or more; shape: a page near the start, or near the end of a list that is not nearly sorted: **E** (`sqlite-008`). Gain over A 4.7-52x, B 15-56x, C 2.9-18x, D 1.72-5.3x, F 1.18-1.35x.
- size: thousands of rows or more; order: random, or many equal keys; shape: a page in the middle: **D** (`redis-012`). Gain over A 1.54-8.1x, B 5.7-9.0x, C 2.7-3.4x, E 9.4-10x.
- order: nearly sorted, each row at most about ten places off; shape: a page in the middle or at the end, or any page of a list of about a hundred rows: **C** (`redis-012`). Gain over A 1.35-14x, B 1.56-16x, D 0.89-1.89x, E 1.50-18x, F 0.84-2.3x. Slower than D in "100 rows, nearly sorted: last 20 rows" (compiled with AVX-512), F in "100 rows, nearly sorted: rows 20 to 40" (compiled with AVX-512).
- Anything else: **D** (`redis-012`), the best over all measured cases without special needs. Gain over A 1.24-27x.

## Notes

- See the path `best-n-of-many-values` if the page always begins at the first row.
- See the path `sorted-items-above-a-limit` if a limit of the value and not a number of rows ends the list.
- See the path `numbers-whose-equals-look-the-same` if the whole list is wanted.
- See the path `scored-lists-joined-in-order` if the scores must first be added up from several lists.
- See the path `first-rows-when-the-first-column-is-sorted` if the rows arrive in the order of their first sort column.
- Every version but the stable sort needs the row number as the last key, or equal rows change places from page to page.
- The heap and the sorted list hold all rows up to the end of the page: they lose as the page moves to the middle.
- The quicksort that goes on only in some parts has no guard here: a bad order can make it take quadratic time. Change to another way after too many cuts.
- Cut the page to the length of the list first; an empty list has no first row. Keys that can be "not a number" need a fixed order, or the versions differ.
