# Several quantiles of one list

Problem: Compute several quantiles of a list that is complete in memory.

Search words: quickselect, percentile, nth_element, selection

## Versions

- **A**: the list is copied and sorted for each quantile
- **B** `jpegturbo-016`: one copy, one sort, then all quantiles are read from it
- **C**: a fresh copy and a selection (partial sort) for each quantile
- **D** `jpegturbo-016`: one copy; the middle quantile is selected first, then the others only in their part of the list. Not if the quantiles are asked for one after the other.
- **E** `polars-005`: a small sorted sample gives two bounds around the quantile; only values between them are copied and searched
- **F** `numpy-022`: one copy; the places that earlier selections have fixed are kept and limit the next selection
- **G** `folly-008`: a digest: the values are put into groups with a mean each, and the quantile is estimated between them. Not exact.

## Go straight to

- size: 100 to 10,000 values, not sorted; use: 3 quantiles: **D** (`jpegturbo-016`). Gain over A 3.2-15x, B 1.25-6.1x, C 1.26-1.46x, E 1.10-1.32x, F 2.2-3.7x, G 2.2-6.6x.
  - If the quantiles are asked for one after the other: **E** (`polars-005`). Gain over A 2.4-13x, B 0.95-5.3x, C 0.99-1.33x, F 1.68-3.4x, G 1.63-5.8x.
- size: 200,000 values or more, not sorted; use: 3 quantiles: **E** (`polars-005`). Gain over A 10-33x, B 3.3-11x, C 2.1-2.3x, D 1.32-1.57x, F 4.1-4.6x, G 5.4-9.0x.
- order: the list is sorted already: **B** (`jpegturbo-016`). Gain over A 2.3-9.7x, C 4.3-17x, D 3.2-6.5x, E 2.7-12x, F 0.81-3.4x, G 2.5-7.5x. Slower than F in "10000 sorted, 3 quantiles" (compiled with AVX-512).
- size: 100 values, not sorted; use: 10 quantiles: **B** (`jpegturbo-016`). Gain over A 4.5-7.9x, C 1.57-2.8x, D 0.89-1.55x, E 1.57-2.8x, F 1.89-3.3x, G 1.48-1.97x. Slower than D in "100 spread, 10 quantiles" (compiled for plain x86-64).
- size: 10,000 to 200,000 values, not sorted; use: 10 quantiles: **D** (`jpegturbo-016`). Gain over A 16-41x, B 1.54-4.1x, C 2.7-3.4x, E 1.40-1.85x, F 3.3-3.6x, G 2.6-3.8x.
  - If the quantiles are asked for one after the other: **E** (`polars-005`). Gain over A 11-29x, B 1.06-2.9x, C 1.50-2.4x, F 1.92-2.3x, G 1.41-2.7x.
- Anything else: **B** (`jpegturbo-016`), the best over all measured cases without special needs. Gain over A 1.82-10x.

## Notes

- See the path `quantiles-of-a-stream` if the values come one by one or do not fit into memory.
- See the path `value-at-sorted-position` if only one quantile is wanted.
- See the path `weighted-quantile-of-a-list` if each value has a weight.
- The quantile is the value of the nearest rank. The list must not be empty and must hold no NaN.
- E falls back to C for fewer than 1,000 values, and also if the sample gave wrong bounds.
- If the list is known to be sorted, read the quantile from it without a copy.
- Not exactly the same result: within one version: G gives an estimate, the others the exact quantile.
