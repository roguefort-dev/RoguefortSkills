# Items picked by checked places

Problem: Copy the items that a list of places names, where a place below zero counts from the end and a wrong place is an error.

Search words: take, bounds check, fancy indexing, numpy

## Versions

- **A**: each place is tested right before its item is copied; a branch handles places below zero
- **B** `sqlite-110`: one pass; the length is added under a mask of the sign, then one unsigned comparison
- **C** `arrow-100`: all places are tested first, left at the first wrong one, then a copy without tests
- **D** `arrow-100`: the same, but the tests are joined without a branch and asked once at the end
- **E** `arrow-100` + `sqlite-110`: the length is added to each place, and one unsigned maximum answers the test
- **F** `arrow-100` + `sqlite-110`: the maximum also tells that no place is below zero; then a copy loop that adds nothing
- **G** `arrow-100`: test and copy in turns, 256 places at a time

## Go straight to

- size: about 10 places: **B** (`sqlite-110`). Gain over A 1.03-2.5x, C 0.98-1.03x, D 1.03-1.16x, E 0.98-1.56x, F 0.87-1.61x, G 1.14-1.30x. Slower than F in "10 of 1000 items, rising places" (compiled for plain x86-64).
- size: 1,000 places or more, the source fits in the cache; shape: no place is below zero:
  - Compiled for plain x86-64: **A**. Gain over B 0.92-0.97x, C 1.31-1.45x, D 1.53-1.64x, E 1.12-1.26x, F 1.50-1.74x, G 1.59-1.63x.
  - Compiled with AVX-512 allowed: **F** (`arrow-100` + `sqlite-110`). Gain over A 1.02-1.38x, B 1.01-1.29x, C 1.46-2.2x, D 1.06-1.24x, E 0.99-1.15x, G 1.00-1.27x.
- size: 1,000 places or more, the source fits in the cache; shape: many places are below zero: **B** (`sqlite-110`). Gain over A 5.1-6.5x, C 1.41-1.69x, D 0.95-1.70x, E 0.88-1.31x, F 0.95-2.3x, G 0.96-1.72x. Slower than E in "100000 of 1000 items, half below zero" (compiled with AVX-512).
- size: the source is far larger than the cache: **D** (`arrow-100`). Gain over A 0.87-1.69x, B 0.88-1.44x, C 0.94-1.08x, E 0.91-1.01x, F 0.99-1.16x, G 0.94-1.14x. Slower than A in "1000000 of 16000000 items, rising places" (compiled with AVX-512), B in "1000000 of 16000000 items, rising places" (compiled with AVX-512).
- hits: one wrong place somewhere in the list:
  - Compiled for plain x86-64: **C** (`arrow-100`). Gain over A 1.50x, B 1.40x, D 2.7x, E 1.36x, F 4.5x, G 2.4x.
  - Compiled with AVX-512 allowed: **E** (`arrow-100` + `sqlite-110`). Gain over A 4.5x, B 4.2x, C 3.0x, D 1.77x, F 2.0x, G 4.0x.
- Anything else: **B** (`sqlite-110`), the best over all measured cases without special needs. Gain over A 0.99-6.5x.

## Notes

- After an error A, B and G have already written a part of the output. The others have written nothing.
- C to G read the list of places twice or more. Nobody may change it in between, or the copy without tests reads outside the source.
