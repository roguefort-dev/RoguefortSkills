# Equal things behind an exact test

Problem: Find the equal ones among many lists of numbers with a hash table and an exact comparison.

Search words: cheap test, fingerprint, bloom, memcmp, checksum

## Versions

- **A**: the hash is made from the whole content
- **B** `sqlite-099`: the same; the full hash is kept and compared before the content
- **C** `vectorscan-034`: the length alone is the hash. Not if many lists of one length may differ in a few places only, or an attacker can choose the lists.
- **D** `vectorscan-034`: the hash is made from the length and four elements at fixed places. Not if many lists of one length may differ in a few places only, or an attacker can choose the lists.

## Go straight to

- shape: lists of 50 to 2,000 items, hardly two of the same length: **C** (`vectorscan-034`). Gain over A 24-526x, B 20-524x, D 1.10-2.0x.
  - If many lists of one length may differ in a few places only, or an attacker can choose the lists: **A**. Gain over B 0.84-1.01x. Slower than B in "1000 lists, sizes 50 to 2,000, two in three equal: ns per list" (compiled with AVX-512).
- shape: many lists have the same length: **D** (`vectorscan-034`). Gain over A 1.95-218x, B 2.1-219x, C 0.90-119x. Slower than C in "100 lists, sizes 1,000 to 1,010, two in three equal: ns per list" (compiled with AVX-512).
  - If many lists of one length may differ in a few places only, or an attacker can choose the lists: **A**. Gain over B 1.00-1.06x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The lists must not be empty for D, or the length must be tested first.
- Lists that differ only between the four places all meet in one chain of D; in C all lists of one length do.
