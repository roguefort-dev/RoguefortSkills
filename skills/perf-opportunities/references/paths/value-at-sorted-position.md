# Value at sorted position

Problem: Find the median or another quantile of one unsorted list of floats.

Search words: quickselect, percentile, nth_element, selection

## Versions

- **A**: a copy is sorted, and one place is read
- **B** `sqlite-008`: a copy goes through the quickselect of the library, which sorts only the part that holds the place
- **C** `sqlite-008`: a quickselect of one's own with the middle of three items as pivot and no guard against the worst case. Not if strangers can choose the order of the input.
- **D**: the values are counted by the upper 16 bits of their sort key; then only the values of the right group are copied and searched
- **E** `polars-005`: a small sample gives two bounds around the place; the values below are counted, only those between the bounds are copied and searched

## Go straight to

- size: 1,000 values; order: not sorted: **B** (`sqlite-008`). Gain over A 2.5-6.9x, C 4.4-5.6x, D 8.3-11x, E 1.03-1.43x.
- size: 100,000 values or more; order: not sorted: **E** (`polars-005`). Gain over A 2.8-26x, B 1.24-2.1x, C 3.2-12x, D 1.57-2.7x.
- order: often sorted already: **A**. Gain over B 2.7-3.9x, C 1.23-1.42x, D 2.3-38x, E 1.38-5.4x.
- Anything else: **E** (`polars-005`), the best over all measured cases without special needs. Gain over A 0.18-26x. Slower than A in "1000 sorted, median" (compiled with AVX-512).

## Notes

- See the path `several-quantiles-of-one-list` if more than one quantile is wanted.
- See the path `quantiles-of-a-stream` if the values come one by one.
- See the path `largest-number-of-a-list` if the place is the last one.
- See the path `weighted-quantile-of-a-list` if each value has a weight.
- If the list is known to be sorted, read the place from it without any copy. The case "often sorted" is for a list of which this is not known.
- The list must not be empty and must hold no NaN.
- E falls back to B if the sample gave wrong bounds. The bracket leaves the input as it is; B and C leave a copy in which the smaller values stand in front.
- In another program B was also the best with 100 values, and with 10,000 values B and E lay close together.
