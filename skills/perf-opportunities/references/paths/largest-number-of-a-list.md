# Largest number of a list

Problem: Find the largest number of an unsorted list of floats.

Search words: median, top-k, reduction, argmax

## Versions

- **A**: a copy is sorted, and its last place is read
- **B** `sqlite-008`: a copy goes through the quickselect of the library with the last place as target
- **C** `sqlite-008`: a copy goes through a quickselect with the middle of three items as pivot
- **D** `sqlite-008`: a copy; one scan finds the place of the largest number, which changes places with the last one
- **E**: one scan that keeps the largest value; no copy, and nothing is moved. Not if the list must be left with its largest number in the last place.

## Go straight to

- size: any: **E**. Gain over A 0.88-41x, B 1.39-2.0x, C 1.14-18x, D 0.88-2.9x. Slower than A in "100000 sorted, last place" (compiled for plain x86-64), D in "100000 random, last place" (compiled for plain x86-64).
  - If the list must be left with its largest number in the last place: **D** (`sqlite-008`). Gain over A 0.78-36x, B 0.57-2.1x, C 1.01-16x. Slower than A in "100000 sorted, last place" (compiled with AVX-512), B in "100000 ten values, last place" (compiled with AVX-512).

## Notes

- See the path `position-of-largest-value` if its place is wanted.
- See the path `largest-of-a-list-with-missing-values` if NaN stands for missing values.
- See the path `value-at-sorted-position` for the median or another quantile.
- The list must not be empty and must hold no NaN: A, B and C stop or give a wrong place with one, and E passes over it.
