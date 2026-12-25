# Order by score then name

Problem: Sort members by a floating-point score and, where scores are equal, by name.

Search words: composite key, memcmp, sorted set, comparator

## Versions

- **A**: a list of pointers; the comparison reads both scores, and both names if the scores are equal
- **B** `duckdb-005`: each member has a text made beforehand, the score as 8 ordered bytes and then the name; texts are compared as bytes. Takes more memory.
- **C** `duckdb-005`: the same text, made for each sort
- **D** `postgresql-011`: the score as an ordered whole number stands beside the index; the names are read only if the numbers are equal

## Go straight to

- order: most scores differ: **D** (`postgresql-011`). Gain over A 1.10-1.16x, B 2.8-3.6x, C 7.1-9.1x.
- order: many members have the same score: **A**. Gain over B 0.86-1.09x, C 1.49-2.8x, D 0.95-1.26x. Slower than B in "sort 300000, equal scores" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `search-by-score-then-name` if one member is looked up in the sorted list.
- See the path `packed-times-compared-field-by-field` if all fields are small numbers packed into one value.
- See the path `sort-by-several-columns` if the keys lie in columns, and the text is short.
- NaN has no place in the order of A. Add +0.0 to a score before it is turned into a whole number, or -0 and +0 stop being equal.
- Two members with the same score and the same name can change places.
