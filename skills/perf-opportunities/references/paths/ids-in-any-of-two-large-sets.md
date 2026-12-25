# Ids in any of two large sets

Problem: Make the union of two large sets of ids, kept as bitmaps of 65,536 bits behind sorted bucket numbers.

Search words: roaring

## Versions

- **A**: the first set is copied, and each id of the second one is added
- **B** `dolphin-302`: the larger set is copied, and each id of the smaller one is added
- **C** `duckdb-101`: the bucket numbers are walked like a merge; in equal buckets whole words are combined, others are copied
- **D** `duckdb-101` + `croaring-025`: the same, and a full bucket is copied without a look at the other one
- **E**: the sets are sorted lists and are merged. Needs a storage order of its own.
- **F** `croaring-008` + `duckdb-101`: only the ids in both sets are counted; the size is the sum of the two sizes less this number. Not if the ids themselves are needed and not only how many there are.

## Go straight to

- shape: dense sets, or few buckets in common: **F** (`croaring-008` + `duckdb-101`). Gain over A 134-12120x, B 128-28940x, C 1.39-295x, D 1.39-281x, E 54-10278x.
  - If the ids themselves are needed and not only how many there are: **C** (`duckdb-101`). Gain over A 22-541x, B 21-544x, D 0.88-1.00x, E 9.0-382x. Slower than D in "unite: both dense, 400 buckets" (compiled for plain x86-64).
- shape: one set with full buckets:
  - Compiled for plain x86-64: **D** (`duckdb-101` + `croaring-025`). Gain over A 172x, B 174x, C 2.1x, E 379x, F 1.11x.
  - Compiled with AVX-512 allowed: **F** (`croaring-008` + `duckdb-101`). Gain over A 577x, B 578x, C 4.2x, D 3.2x, E 1206x.
    - If the ids themselves are needed and not only how many there are: **D** (`duckdb-101` + `croaring-025`). Gain over A 178x, B 179x, C 1.30x, E 373x.
- shape: both thin (about 1 id in 500): **F** (`croaring-008` + `duckdb-101`). Gain over A 4.8-14x, B 4.7-14x, C 1.41-2.1x, D 1.41-2.1x, E 1.18-3.4x.
  - If the ids themselves are needed and not only how many there are:
    - Compiled for plain x86-64: **E**. Gain over A 4.1x, B 3.9x, C 1.19x, D 1.20x.
      - If the storage order is given: **C** (`duckdb-101`). Gain over A 3.4x, B 3.3x, D 1.00x.
    - Compiled with AVX-512 allowed: **C** (`duckdb-101`). Gain over A 6.6x, B 6.5x, D 1.00x, E 1.59x.
- shape: one set about 1,000 times smaller: **F** (`croaring-008` + `duckdb-101`). Gain over A 1.82-1071x, B 1.76-6.3x, C 1.40-2.4x, D 1.40-2.3x, E 100-288x.
  - If the ids themselves are needed and not only how many there are: **C** (`duckdb-101`). Gain over A 1.30-517x, B 1.26-2.6x, D 0.96-1.00x, E 71-139x.
- Anything else: **C** (`duckdb-101`), the best over all measured cases without special needs. Gain over A 1.30-541x.

## Notes

- See the path `ids-in-both-of-two-large-sets` for the ids in both sets.
- See the path `ids-in-the-first-set-only` for the difference.
- See the path `one-set-inside-another` if you only ask whether all members of one hash set are in the other.
- See the path `two-sets-with-a-common-member` if you only ask whether two hash sets have a member in common.
- See the path `paged-set-inside-another` if you only ask whether all ids of one paged set are in the other.
- F needs the size of each set, kept up to date at every change.
