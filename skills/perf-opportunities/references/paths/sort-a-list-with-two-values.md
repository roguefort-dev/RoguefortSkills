# Sort a list with two values

Problem: Sort a list of whole numbers that often holds only two different values.

Search words: three-way partition, quicksort, low cardinality

## Versions

- **A**: the unstable sort of the library
- **B**: count how often the smaller value stands in the list, in a pass that writes nothing; stop at a third value and sort as usual; else fill the list with both values. Not if equal items can still be told apart (records with a key, 0.0 and -0.0, text in any case).
- **C** `highway-004`: overwrite the list with the smaller value while counting it, then fill the rest with the larger one; at a third value restore the front and sort as usual. Not if equal items can still be told apart (records with a key, 0.0 and -0.0, text in any case).
- **D** `highway-003` + `highway-004`: look at 64 spread items first and overwrite as in C only if they show two values at most. Not if equal items can still be told apart (records with a key, 0.0 and -0.0, text in any case).
- **E** `rayon-011`: a quicksort of your own that puts all items equal to the pivot in the middle

## Go straight to

- shape: only two different values: **B**. Gain over A 1.42-6.1x, C 0.87-1.32x, D 0.87-1.58x, E 1.18-16x. Slower than C in "32 numbers, two values, half each" (compiled for plain x86-64), D in "32 numbers, two values, half each" (compiled for plain x86-64).
  - If equal items can still be told apart (records with a key, 0.0 and -0.0, text in any case): **A**. Gain over E 0.55-3.0x. Slower than E in "1000 numbers, two values, one of them 1%" (compiled for plain x86-64).
- shape: one value, three or more, or two with a rare third one: **A**. Gain over B 0.99-1.15x, C 0.99-1.56x, D 0.99-1.56x, E 1.26-4.6x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The sort of the library already splits off equal items, which is why E gains nothing over it.
- A third value near the end costs B and C the pass and the sort. If that is common, sort at once.
