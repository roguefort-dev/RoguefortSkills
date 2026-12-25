# Pairs held by several rows

Problem: Find the pairs of numbers that occur in two or more rows, unless the work would be above a limit.

Search words: hash table, inverted index, common subexpression

## Versions

- **A**: all pairs of all rows are counted in a hash table, then the work is compared with the limit
- **B** `redis-038`: the work is worked out from the lengths of the rows and compared with the limit first
- **C** `redis-038`: the limit first, then all numbers that occur in a single row are dropped
- **D** `redis-038` + `meshopt-007`: the limit first; a first pass sets a bit for the hash of each pair and a second bit if it was set, and only pairs with the second bit are counted
- **E** `redis-038` + `highway-006`: the limit first; each pair is one word, and the list of words is sorted
- **F** `redis-038` + `highway-006`: the limit first, single numbers dropped, then the words are sorted

## Go straight to

- use: the work lies above the limit: **C** (`redis-038`). Gain over A 1077-1087794x, B 1.00-1.05x, D 1.00-1.08x, E 1.01-1.10x, F 1.00-1.09x.
- hits: nearly every number occurs in several rows: **F** (`redis-038` + `highway-006`). Gain over A 1.35-1.68x, B 1.35-1.67x, C 1.30-1.44x, D 1.24-1.55x, E 0.97-1.07x.
- hits: half of the numbers or more occur in one row only: **F** (`redis-038` + `highway-006`). Gain over A 7.9-1858x, B 7.9-1836x, C 0.96-1.78x, D 2.9-596x, E 3.5-864x.
- Anything else: **F** (`redis-038` + `highway-006`), the best over all measured cases without special needs. Gain over A 1.35-1053532x.

## Notes

- See the path `pairs-shared-by-rows-of-signs` if the numbers have signs and each pair is to be added only once.
- See the path `renamed-files-paired` to find for each file the one that is most alike.
- Both numbers of a pair must fit into one word. The numbers of a row must stand in rising order, each of them once, or one pair is counted as two.
- Above the limit all versions but the first do the same work: choose among them by the other cases.
- The numbers were counted in an array with a place for each possible number. Large numbers with gaps need a hash table there, which was not measured.
