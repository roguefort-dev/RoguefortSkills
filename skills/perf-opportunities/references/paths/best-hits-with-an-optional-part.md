# Best hits with an optional part

Problem: Find the k best rows of a sorted list of required rows, where the rows of a second list add to the score.

Search words: top-k, conjunction, upper bound, intersection

## Versions

- **A**: both lists are walked for every required row
- **B** `tantivy-008`: the second list is asked only if the row could still get among the k best with its help. Not if the highest possible score of each part is not known in advance.
- **C** `lucene-038`: once the first score alone can no longer reach the k best, only rows that stand in both lists are visited. Not if the highest possible score of each part is not known in advance.
- **D** `lucene-038` + `tantivy-008`: both tests. Not if the highest possible score of each part is not known in advance.

## Go straight to

- hits: about 1 of 100 rows has the optional part, or far fewer; use: k is small against the number of such rows: **C** (`lucene-038`). Gain over A 1.74-25x, B 2.1-33x, D 1.00-2.6x.
  - If the highest possible score of each part is not known in advance: **A**.
- hits: fewer rows have the optional part than are wanted: **A**. Gain over B 0.91-1.19x, C 1.00-1.10x, D 1.09-1.28x.
- hits: about 1 of 5 rows has the optional part; use: k of about 10, and the required part gives as much as the optional one or more: **B** (`tantivy-008`). Gain over A 1.86-3.0x, C 1.82-2.9x, D 1.79-2.8x.
  - If the highest possible score of each part is not known in advance: **A**.
- hits: about 1 of 5 rows has the optional part; use: other cases: **A**. Gain over B 0.90-1.34x, C 0.97-1.00x, D 0.98-1.09x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `best-sums-over-several-lists` if no list is required.
- The scores must not be negative.
- Equal scores: the versions agree only if the earlier row wins in all tests; compare with "greater" and not "greater or equal".
