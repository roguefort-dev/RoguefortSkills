# Next id in any list after jumps

Problem: Find, for rising targets, the next id at or after each target that stands in at least one of many sorted lists.

Search words: union, disjunction, posting list, advance

## Versions

- **A**: a heap over all lists; the lists that are behind the target jump ahead with doubling steps
- **B** `tantivy-009`: all lists set their bits in one bitmap over all ids, which is read from the target on
- **C** `lucene-041`: the 16 longest lists stay lists in a heap, all others are joined into one bitmap

## Go straight to

- size: about 100 jumps; shape: up to 16 long lists and hundreds of short ones: **C** (`lucene-041`). Gain over A 2.7-7.5x, B 5.6-11x.
- size: about 100 jumps; shape: about 60 long lists and hundreds of short ones: **A**. Gain over B 4.3-6.8x, C 3.4-5.2x.
- size: thousands of jumps and more: **B** (`tantivy-009`). Gain over A 2.0-29x, C 1.13-19x.
- Anything else: **B** (`tantivy-009`), the best over all measured cases without special needs. Gain over A 0.15-29x. Slower than A in "60 long and 200 short lists, 100 jumps, ns per jump" (compiled for plain x86-64).

## Notes

- See the path `ids-in-any-of-many-lists` if every id is visited.
- See the path `ids-counted-in-any-list` if only the number of ids is wanted, over the whole range.
- B and C need one bit for every possible id.
- The targets must rise. The largest 32-bit number stands for "none" in all versions, so it cannot be an id.
- C reads every list beyond the 16 longest in full before the first answer. If many more than 16 lists are long, that costs more than all the jumps.
