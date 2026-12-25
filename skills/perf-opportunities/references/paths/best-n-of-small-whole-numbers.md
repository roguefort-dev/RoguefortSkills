# Best n of small whole numbers

Problem: Find the n smallest of many whole numbers that lie between 0 and 64, with their places; of equal ones the first.

Search words: top-k, quickselect, counting sort

## Versions

- **A**: a heap of pairs of value and place in which the new one replaces the worst
- **B** `faiss-106`: a heap with value and place in one whole number
- **C**: a list of places for each value; the limit goes down as soon as the lists below it hold n. Takes more memory.

## Go straight to

- size: any: **C**. Gain over A 1.17-16x, B 1.02-6.9x.
  - If memory is tight: **B** (`faiss-106`). Gain over A 1.14-2.3x.

## Notes

- See the path `best-n-of-many-values` if the values are real numbers or large.
- The lists need n places for each possible value: only for few possible values.
