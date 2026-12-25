# Two lists with checked index

Problem: Read and write two or more lists with one index in a language that tests every index against the length.

Search words: bounds check, zip, assert, go, iterator

## Versions

- **A**: the loop runs to a count that is not the length of any of the lists, and each access is tested
- **B** `pebble-103`: the lists are cut to the length that the loop needs first; the loop then runs up to this length
- **C** `highway-029`: one test finds how far the index is away from every limit; up to there the loop reads without tests, the rest with them
- **D** `tokio-057`: the lengths are tested once, and in the loop the compiler is told that the index is below them. Not if nothing tests the lengths before the loop.
- **E** `duckdb-096`: iterators over the lists that run side by side, without an index
- **F** `h2o-070`: the last item of a group is touched first, so that its test covers the others

## Go straight to

- shape: loops that go through whole lists: one item, three neighbours or groups of four at a time; size: 7 to 100,000 items: **B** (`pebble-103`). Gain over A 0.91-5.6x, C 0.85-3.8x, D 0.99-3.9x, E 0.86-1.37x, F 0.94-3.7x. Slower than C in "three neighbours, 1000 items" (compiled with AVX-512), E in "sum of products, 100000 items" (compiled with AVX-512).
- shape: a few neighbours are read at places that a list names: **B** (`pebble-103`). Gain over A 2.1-2.7x, C 1.01-1.48x, F 1.00-1.48x.
- Anything else: **B** (`pebble-103`), the best over all measured cases without special needs. Gain over A 0.91-5.6x.

## Notes

- If a list is too short, B, D and E stop the program before the first item is written, A, C and F only when they reach the end of it.
- B and E lie close together: E is ahead for sums of products, B for the loop over single items. C and D use unsafe code and were no better as a whole.
- Look at the machine code first: a loop without a call to the error routine needs none of this.
