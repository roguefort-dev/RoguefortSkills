# Deleted rows out of matches

Problem: Take the deleted rows out of the matches of a query, which are one bit for each row.

Search words: delete bitmap, tombstone, and-not, sparse

## Versions

- **A**: one bit for each living row, joined with AND
- **B** `lucene-114`: a sorted list of the deleted rows; the bit of each is cleared
- **C** `lucene-114`: a sorted list of only those 64-bit words that have a deleted row, with their bits, and a start for every 4,096 rows
- **D** `ares-071` + `lucene-114`: the same words in a hash table
- **E** `croaring-001`: ranges of 65,536 rows, each with nothing, a short list or bits

## Go straight to

- rate: 1 in 1,000 rows deleted, or fewer; use: speed counts: **C** (`lucene-114`). Gain over A 0.72-4664x, B 0.97-2.9x, D 1.53-47x, E 1.07-37x. Slower than A in "16000000 rows, 16000 deleted, single windows of 4,096 rows, ns per window" (compiled with AVX-512).
- rate: 1% to 10% deleted; order: anywhere; use: speed counts: **A**. Gain over B 2.4-43x, C 1.28-5.5x, D 2.5-43x, E 1.11-12x.
- rate: about 1% deleted; order: side by side; use: speed counts: **E** (`croaring-001`). Gain over A 3.0-46x, B 13-133x, C 0.95-1.43x, D 2.3-49x.
- rate: a handful of deleted rows; use: memory counts (fewest bytes): **B** (`lucene-114`). Gain over A 313-50000x, C 5.6-394x, D 6.8x, E 1.70-148x.
- rate: 1 in 1,000 to 1% deleted; use: memory counts (fewest bytes): **E** (`croaring-001`). Gain over A 6.1-53x, B 1.69-17x, C 1.18-5.3x, D 1.80-15x.
- rate: 10% deleted; use: memory counts (fewest bytes): **A**. Gain over B 3.0x, C 1.50-1.51x, D 2.8-4.5x, E 1.00-1.19x.
- Anything else: **C** (`lucene-114`), the best over all measured cases without special needs. Gain over A 0.18-4664x. Slower than A in "16000000 rows, 1600000 deleted, single windows of 4,096 rows, ns per window" (compiled with AVX-512).

## Notes

- The lists stand for deletions that are fixed while queries run; a new deletion makes a new list.
