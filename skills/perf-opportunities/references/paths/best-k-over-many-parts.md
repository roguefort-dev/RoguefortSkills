# Best k over many parts

Problem: Find the best k items over several parts, each of which can give its own best items in order.

Search words: top-k, priority queue, shard

## Versions

- **A**: every part is asked for k items, then all are merged
- **B** `lucene-025`: every part is asked for its share of k by its size, with a small margin (factor 1); parts whose last item is still among the best are asked again
- **C** `lucene-025`: the same with a margin of factor 3
- **D** `lucene-025`: the same with a margin of factor 16
- **E** `folly-006`: one item from each part, then always one more from the part that gave the last best one. Not if the search of a part cannot go on after its last result.

## Go straight to

- shape: good items at random places, or most of them in one part; use: any k (fewest per query): **E** (`folly-006`). Gain over A 3.6-29x, B 1.74-12x, C 1.15-5.3x, D 1.85-8.2x.
  - If the search of a part cannot go on after its last result: **C** (`lucene-025`). Gain over A 1.43-19x, B 1.02-5.4x, D 0.85-3.8x. Slower than D in "30 parts, each half as large as the last, at least 1,000, good items at random places, k 100, results asked" (compiled for plain x86-64).
- shape: all parts have good items, some a little better ones; use: k of about 10 (fewest per query): **E** (`folly-006`). Gain over A 3.6-7.7x, B 3.0-3.3x, C 2.8-3.1x, D 3.3-7.0x.
  - If the search of a part cannot go on after its last result: **C** (`lucene-025`). Gain over A 1.15-2.7x, B 1.02-1.19x, D 1.12-2.5x.
- shape: all parts have good items, some a little better ones; use: k of 100 or more (fewest per query): **E** (`folly-006`). Gain over A 4.8-29x, B 3.5-23x, C 2.3-19x, D 2.0-7.6x.
  - If the search of a part cannot go on after its last result: **D** (`lucene-025`). Gain over A 1.15-8.1x, B 1.09-6.0x, C 0.86-4.2x. Slower than C in "5 parts, equal, good items parts differ a little, k 100, results asked" (compiled for plain x86-64).

## Notes

- This counts the results that are asked for. E asks each part many times: over a network its many short questions cost more than the results they save.
- If the parts differ much in quality and k is 100 or more, a larger margin asks for fewer items in all.
- Equal items in several parts need a fixed order (number of the part, then of the item).
- Leave out empty parts first.
