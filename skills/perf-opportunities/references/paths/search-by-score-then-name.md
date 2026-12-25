# Search by score then name

Problem: Find the place of a member in a list that is sorted by a floating-point score and then by name.

Search words: sorted set, comparator, skip list, composite key

## Versions

- **A**: a sorted list of pointers; the comparison reads both scores, and both names if the scores are equal
- **B** `duckdb-005`: each member has a text made beforehand, the score as 8 ordered bytes and then the name; texts are compared as bytes. Takes more memory.
- **C** `postgresql-011`: the score as an ordered whole number stands beside each index; names are read only if the numbers are equal

## Go straight to

- order: most scores differ: **C** (`postgresql-011`). Gain over A 1.22-1.53x, B 1.51-2.3x.
- order: many members have the same score: **A**. Gain over B 0.84-1.10x, C 0.97-1.22x. Slower than B in "search in 1000, equal scores" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `order-by-score-then-name` if the whole list is to be sorted.
- See the path `sort-by-several-columns` if rows of several columns are to be sorted.
- See the path `take-the-smallest-items` if the members at the start are taken out, without a search.
- NaN has no place in the order. Add +0.0 to a score before it is turned into a whole number, or -0 and +0 stop being equal.
- All versions were measured with the same halving loop: without a branch in lists of a thousand, with a branch in longer ones.
