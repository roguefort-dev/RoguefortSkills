# Paged set inside another

Problem: Two sets of ids are kept as sorted pages of 512 bits; tell whether all ids of one are in the other.

Search words: subset, roaring, containment

## Versions

- **A**: every id of the smaller set is looked up in the other one
- **B**: every id is tested, but a cursor walks along the pages of the larger set
- **C** `duckdb-101`: page by page, a word of one set and not the word of the other; the first bit that is left ends it
- **D** `croaring-008`: the common ids of all pages are counted, and the sum is compared with the stored number of ids. Not if the set does not keep the number of its ids.
- **E** `croaring-022`: the common ids of a page are counted and compared with the stored number of this page; the first difference ends it. Not if the pages do not keep the number of their ids.

## Go straight to

- hits: the set is inside, or the id that is missing stands near the end:
  - Compiled for plain x86-64: **C** (`duckdb-101`). Gain over A 4.7-194x, B 1.59-67x, D 1.19-1.53x, E 1.22-1.58x.
  - Compiled with AVX-512 allowed: **D** (`croaring-008`). Gain over A 5.9-332x, B 2.4-110x, C 1.15-1.82x, E 1.04-1.15x.
    - If the set does not keep the number of its ids: **E** (`croaring-022`). Gain over A 5.6-301x, B 2.2-99x, C 1.11-1.65x.
      - If the pages do not keep the number of their ids: **C** (`duckdb-101`). Gain over A 4.5-183x, B 1.44-60x.
- hits: an id that is missing stands near the start: **C** (`duckdb-101`). Gain over A 1.50-96x, B 1.03-27x, D 1.28-88x, E 0.81-2.1x. Slower than E in "thin, 200 of 60,000; one too many at the start, ns per question" (compiled with AVX-512).
- Anything else: **C** (`duckdb-101`), the best over all measured cases without special needs. Gain over A 1.50-194x.

## Notes

- See the path `range-of-one-paged-set-into-another` to take ids over into another set.
- See the path `ids-in-both-of-two-large-sets` for the ids in both sets.
- See the path `ids-in-any-of-two-large-sets` for the union.
- D always goes through all pages. If a missing id is likely, use C or E.
- The stored numbers have to follow each change of the set; that cost was not timed.
