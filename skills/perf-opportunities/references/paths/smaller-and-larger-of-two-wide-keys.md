# Smaller and larger of two wide keys

Problem: Put the smaller of two keys of two 64-bit words into one list and the larger into another.

Search words: min/max, sorting network, conditional move

## Versions

- **A**: a branch on the first words, and one on the second words if the first are equal
- **B** `jemalloc-081`: both words as one number of 128 bits, one comparison, the result picks by a mask
- **C** `jemalloc-081`: 2 x (order of the first words) + (order of the second words), the result picks by a mask
- **D** `highway-085`: two keys in a register: less and equal for all words at once, then the result of the second word is moved to the first and spread over both. Needs AVX2.
- **E**: the same with the words moved before they are compared. Needs AVX2.

## Go straight to

- shape: either key can be the smaller one: **D** (`highway-085`). Gain over A 4.4-9.8x, B 1.20-1.68x, C 2.1-3.1x, E 1.03-1.25x.
  - On a processor without AVX2: **B** (`jemalloc-081`). Gain over A 3.4-5.9x, C 1.70-1.90x.
- shape: the smaller key is nearly always on the same side: **D** (`highway-085`). Gain over A 1.14-1.41x, B 1.30-1.65x, C 2.2-3.1x, E 1.08-1.24x.
  - On a processor without AVX2: **A**. Gain over B 1.13-1.17x, C 1.94-2.2x.
- Anything else: **B** (`jemalloc-081`), the best over all measured cases without special needs. Gain over A 0.86-6.2x. Slower than A in "smaller key nearly always left, in the cache" (compiled for plain x86-64).

## Notes

- See the path `sort-records-by-two-numbers` if a whole list is sorted by two numbers.
- See the path `neighbouring-rows-differ` if only equal or not equal is asked.
- The words are compared as unsigned numbers. For signed ones flip the top bit of the first word.
- B and C were kept out of lanes: one pair after another, as in a merge.
