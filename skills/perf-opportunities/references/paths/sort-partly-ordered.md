# Sort partly ordered

Problem: Give the row numbers that sort a column of 32-bit keys which may already be partly in order. Equal keys keep the order of their rows.

Search words: radix sort, argsort, merge sort, timsort, presorted

## Versions

- **A**: always a radix sort of key and row number; a byte that is the same in all keys gets no pass
- **B**: the stable sort of the library on row numbers; it finds stretches that are in order
- **C**: the library sort on numbers of 64 bits made of key and row
- **D** `onetbb-006`: one pass over all keys asks whether they rise or strictly fall; the answer is then the row numbers up or down, else the radix sort
- **E** `onetbb-006` + `duckdb-004`: the pass also counts the places where the keys fall; fewer than one in 100 rows go to the library sort
- **F** `onetbb-006`: the test for rising keys stops at the first place where they fall
- **G** `highway-003`: 32 keys spread over the column are looked at; only if at most one of them is out of order, or if they all fall, the whole column is tested
- **H** `entt-007`: an insertion sort that gives up after 8 moves for each row and then calls the radix sort
- **I** `questdb-007`: stretches in order are grown around a few places and merged; a short stretch leads to the radix sort
- **J** `questdb-007`: the same, and strictly falling stretches count too
- **K** `rayon-010`: every rising stretch is a run, and neighbours are merged in rounds
- **L** `rayon-010`: the same; stretches below 24 rows are first made longer by insertion

## Go straight to

- order: random, few different values, or falling with equal keys: **A**. Gain over B 1.06-4.8x, C 1.31-5.0x, D 1.01-1.05x, E 1.01-1.16x, F 0.99-1.02x, G 0.98-1.02x, H 1.85-4.3x, I 0.99-1.01x, J 0.99-1.01x, K 3.8-18x, L 4.1-16x.
- order: sorted, all equal or strictly falling:
  - Compiled for plain x86-64: **D** (`onetbb-006`). Gain over A 6.7-27x, B 2.5-3.1x, C 2.6-4.2x, E 1.88-2.3x, F 1.71-20x, G 1.55-1.95x, H 4.7-44x, I 1.79-20x, J 2.1-2.4x, K 3.0-70x, L 1.92-76x.
  - Compiled with AVX-512 allowed: **E** (`onetbb-006` + `duckdb-004`). Gain over A 10-48x, B 3.8-5.5x, C 2.9-4.7x, D 1.07-1.22x, F 2.6-36x, G 2.8-4.3x, H 7.6-67x, I 2.9-36x, J 3.1-4.3x, K 2.9-123x, L 2.9-128x.
- order: one row in ten exchanged with its neighbour, or 1,000 rows with two pairs of rows exchanged at random places: **H** (`entt-007`). Gain over A 2.5-5.1x, B 3.4-15x, C 3.1-10x, D 2.6-5.2x, E 3.6-5.3x, F 2.6-5.1x, G 2.6-5.1x, I 2.2-5.1x, J 2.2-5.1x, K 1.92-17x, L 1.37-2.3x.
- size: 1,000 rows; order: sorted with 1% new rows at the end, or two sorted halves: **L** (`rayon-010`). Gain over A 1.11-3.1x, B 1.00-2.5x, C 1.63-3.9x, D 1.12-3.2x, E 1.02-2.5x, F 1.13-3.3x, G 1.14-3.3x, H 2.0-2.4x, I 0.80-3.4x, J 0.89-3.4x, K 0.96-2.6x. Slower than I in "1000 rows, two sorted halves" (compiled with AVX-512), J in "1000 rows, two sorted halves" (compiled with AVX-512).
- size: 50,000 rows or more; order: sorted with 1% new rows at the end, or two sorted halves: **B**. Gain over A 1.16-1.25x, C 2.5-3.4x, D 1.17-1.27x, E 1.01-1.09x, F 1.20-1.31x, G 1.18-1.30x, H 2.3-2.5x, I 1.28-1.33x, J 1.31-1.34x, K 1.16-3.5x, L 1.16-2.7x.
- size: 50,000 rows or more; order: one pair of rows in 1,000 exchanged, at random places: **A**. Gain over B 4.2-6.7x, C 1.90-2.2x, D 1.02-1.03x, E 4.3-6.7x, F 1.00-1.01x, G 1.00-1.01x, H 1.90-1.98x, I 1.00-1.03x, J 1.01x, K 1.69-2.4x, L 1.50-2.3x.
- Anything else: **D** (`onetbb-006`), the best over all measured cases without special needs. Gain over A 0.95-44x.

## Notes

- See the path `rows-slightly-out-of-order` if rows arrive in batches and must stay sorted.
- See the path `linked-list-in-order` if the items are a linked list.
- See the path `runs-of-uneven-length-merged` if the runs are known and only the order of the merges is open.
- See the path `quicksort-with-the-first-item-as-pivot` if the sort is a quicksort of your own that gets slow on sorted input.
- See the path `sort-a-column-in-parts` if the column lies in several parts.
- See the path `list-that-changed-a-little` if a short list was in order and a few items have moved by a few places.
- If the order is not known, D and F lose next to nothing on random keys and win most on sorted ones.
- One row out of order at the end makes the whole test of D or F useless. It then costs a pass over the keys.
- The limit in H is needed: without it an unfavourable order takes quadratic time.
