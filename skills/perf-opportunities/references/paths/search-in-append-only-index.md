# Search in append only index

Problem: Find the place of a key in a sorted array that only grows at its end.

Search words: append only, interpolation search

## Versions

- **A**: a binary search with a branch
- **B**: a binary search without branches
- **C** `kafka-078`: if the key is not below the 512th key from the end, only the last 512 keys are searched, else all others
- **D**: steps of doubling length from the end back, then a binary search in the last step
- **E** `kafka-075`: every 64th key also stands in a small array of its own; that is searched, then the smaller keys in one block of 64 are counted
- **F**: the place is guessed from the value of the key, three times at most, then a binary search in what is left
- **G**: steps of doubling length from the place of the last answer, then a binary search in the last step

## Go straight to

- size: about 4,000 keys: **C** (`kafka-078`). Gain over A 1.10-4.2x, B 0.89-1.32x, D 1.30-1.59x, E 0.80-3.0x, F 1.00-4.3x, G 1.05-3.1x. Slower than B in "4,000 keys with skewed steps, lookups anywhere" (compiled with AVX-512), E in "4,000 keys with uneven steps, lookups anywhere" (compiled with AVX-512).
- size: a million keys or more; order: lookups all over the array or near the end; shape: keys at even distances: **F**. Gain over A 2.0-4.2x, B 1.85-2.5x, C 1.00-2.9x, D 1.43-5.3x, E 1.23-3.2x, G 2.8-11x.
- size: a million keys or more; order: lookups near the end; shape: uneven distances: **C** (`kafka-078`). Gain over A 1.28-3.4x, B 1.17-1.90x, D 1.14-1.49x, E 1.25-2.2x, F 1.63-3.1x, G 2.4-2.9x.
- size: a million keys or more; order: each lookup a little behind the one before: **G**. Gain over A 2.3-3.3x, B 1.72-2.6x, C 1.86-2.6x, D 2.6-4.1x, E 1.50-4.1x, F 0.97-5.3x.
- Anything else: **C** (`kafka-078`), the best over all measured cases without special needs. Gain over A 0.69-4.2x. Slower than A in "16,000,000 keys with even steps, lookups anywhere" (compiled with AVX-512).

## Notes

- See the path `newest-entry-in-a-chain-of-blocks` if the keys lie in blocks that only know the one before.
- See the path `width-of-search-nodes` if the array rarely changes and may have another layout.
- E is quick only if the processor compares several 64-bit numbers at once. The plain x86-64 build cannot, so there it is no better than a binary search.
- G needs a place that is kept for each reader. A reader that jumps pays two searches.
- The small array of E takes 1/64 more memory and gets a key with every 64th append.
- The plain x86-64 build made A without a branch as well, so A and B are nearly the same code there.
- C reads the 512th key from the end first, so the array must not be empty.
- For lookups all over a large array with uneven distances the runs do not settle which version is best. D, F and G were never the best there.
