# Number of members of a changing set

Problem: Keep a set of numbers as bits in pages of 512, and say how many members it has after each batch of changes.

Search words: popcount, cardinality, dirty

## Versions

- **A**: all pages are counted at each question
- **B**: all pages are counted, but only if anything has changed since the last question
- **C** `harfbuzz-050`: a count for each page; a change only marks the count as old, and a question counts the marked pages again
- **D**: a total; each change first asks whether the bit has that value already, with a branch
- **E** `croaring-053`: a total; each change adds the difference between the old and the new word, without a branch
- **F**: a count for each page and a total; a page that is written as a whole is counted while it is written

## Go straight to

- size: about 1 to 100 changes between two questions, fewer than one for each page: **E** (`croaring-053`). Gain over A 5.0-11605x, B 5.1-11553x, C 1.76-1448x, D 0.96-3.0x.
- size: a dozen changes or more for each page between two questions: **A**. Gain over B 1.06-1.14x, C 0.93-1.08x, D 2.6-3.9x, E 0.96-1.31x.
- size: thousands of changes between two questions, spread over many more pages: **E** (`croaring-053`). Gain over A 6.1-11x, B 6.2-11x, C 1.86-6.9x, D 2.4-2.9x.
- shape: whole pages are written, once between two questions: **F**. Gain over A 1.97-78x, C 1.30-17x, E 1.22-2.9x.
- shape: whole pages are written, several times between two questions, about 1 page in 50: **F**. Gain over A 5.8-9.7x, C 1.32-3.1x, E 1.77-2.8x.
- shape: whole pages are written, several times between two questions, 1 page in 8 or more: **C** (`harfbuzz-050`). Gain over A 1.15-3.0x, E 2.6-3.7x, F 0.86-2.1x. Slower than F in "8 pages, 1 whole pages changed 8 times between questions: members, ns per question" (compiled with AVX-512).
- Anything else: **E** (`croaring-053`), the best over all measured cases without special needs. Gain over A 0.31-11605x. Slower than A in "200 pages, 100 whole pages changed 8 times between questions: members, ns per question" (compiled for plain x86-64).

## Notes

- See the path `runs-in-a-changing-set` if the number of runs of neighbouring members is wanted.
- In D, E and F every way that changes the set must also correct the count; in B and C it must leave the mark.
- Count a marked page of C in a function of its own that is not inlined. Written inline, the AVX-512 build counted every page and kept only the marked results, so C took as long as A.
