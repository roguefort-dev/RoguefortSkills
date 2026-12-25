# Sorted items above a limit

Problem: Give all items at or above a limit, from large to small.

Search words: quickselect, lazy sort

## Versions

- **A**: all items sorted, taken from the front until one is below the limit
- **B**: all items made a heap, the largest taken out until one is below the limit
- **C** `redis-012`: the k items above the limit counted, brought to the front by a selection, then these sorted
- **D** `filament-002`: one pass swaps the items above the limit to the front, then these are sorted
- **E** `embree-012`: items above the limit copied to the output behind a test, then these are sorted
- **F** `embree-012`: each item written to the output, the place goes on by the result of the test; then these are sorted

## Go straight to

- hits: up to about half of the items above the limit: **F** (`embree-012`). Gain over A 2.1-48x, B 2.7-13x, C 1.23-5.8x, D 0.92-3.1x, E 1.20-1.97x.
- hits: all or nearly all items above the limit: **A**. Gain over B 2.7-5.4x, C 0.88-1.00x, D 0.94-1.01x, E 0.96-1.00x, F 0.91-0.96x. Slower than C in "50000 items, 100% above, ns per item" (compiled with AVX-512).
- Anything else: **F** (`embree-012`), the best over all measured cases without special needs. Gain over A 1.04-48x.

## Notes

- See the path `smallest-k-with-row` if a number of items is given, not a limit.
- See the path `page-out-of-a-sorted-list` if a number of rows and not a limit of the value ends the list.
- Items with equal keys can come in another order in each version, unless a number in the item is compared as well.
- F writes every item: the output needs room for all of them.
