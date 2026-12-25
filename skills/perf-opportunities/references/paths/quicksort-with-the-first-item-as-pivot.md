# Quicksort with the first item as pivot

Problem: Sort a list of 32-bit numbers in place.

Search words: radix sort, insertion sort, introsort

## Versions

- **A**: a quicksort that takes the first item of each range as its pivot and goes on down to one item. Not if somebody who wishes you harm can choose the order of the numbers.
- **B** `duckdb-004`: the median of the first, middle and last item is the pivot; ranges below 16 items are sorted by insertion. Not if somebody who wishes you harm can choose the order of the numbers.
- **C** `duckdb-004`: the same, but the split walks from both ends, so equal items go to both sides. Not if somebody who wishes you harm can choose the order of the numbers.
- **D** `xxhash-029`: the unstable sort of the library, with the comparison built in
- **E** `rayon-010`: the stable sort of the library, which finds stretches that are already in order

## Go straight to

- order: any, nearly sorted, or only a few different numbers: **D** (`xxhash-029`). Gain over A 2.9-39x, B 1.03-21x, C 0.85-6.5x, E 1.09-1.63x. Slower than C in "1000000 numbers, nearly sorted" (compiled with AVX-512).
- order: sorted already, or falling: **E** (`rayon-010`). Gain over A 25-2147x, B 3.6-37x, C 3.7-16x, D 0.80-1.69x. Slower than D in "100 numbers, falling" (compiled for plain x86-64).
- Anything else: **D** (`xxhash-029`), the best over all measured cases without special needs. Gain over A 2.9-2314x.

## Notes

- See the path `numbers-whose-equals-look-the-same` if the choice is only between the sorts of a library.
- See the path `sort-partly-ordered` if row numbers are wanted, or a cheap test for sorted input.
- A takes quadratic time on sorted and on falling numbers, A and B on lists with few different numbers. For every fixed rule to choose a pivot there is an order that makes it quadratic; the sorts of the library guard against that.
- E needs extra memory while it runs, up to the size of the list.
- If items hang on the numbers, "same" holds only for E: the others may change the order of equal numbers.
