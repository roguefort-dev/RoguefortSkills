# Ids in both of two large sets

Problem: Find the ids that are in both of two large sets, kept as bitmaps of 65,536 bits behind sorted bucket numbers.

Search words: roaring, intersection, galloping

## Versions

- **A**: each id of the first set is looked up in the second one
- **B** `dolphin-302`: each id of the smaller set is looked up in the larger one
- **C** `duckdb-101`: the bucket numbers are walked like a merge; in equal buckets whole words are combined
- **D** `duckdb-101` + `croaring-025`: the same, and if one bucket is full, the other one is copied
- **E** `croaring-003`: the sets are sorted lists; steps that double go through the longer one. Needs a storage order of its own.
- **F** `croaring-008` + `duckdb-101`: whole words are combined and only counted, nothing is stored. Not if the ids themselves are needed and not only how many there are.

## Go straight to

- shape: dense sets, or few buckets in common: **F** (`croaring-008` + `duckdb-101`). Gain over A 126-14262x, B 125-14240x, C 1.39-15x, D 1.39-15x, E 111-3368x.
  - If the ids themselves are needed and not only how many there are: **C** (`duckdb-101`). Gain over A 20-4970x, B 20-4962x, D 0.95-1.01x, E 18-1174x.
- shape: one set with full buckets:
  - Compiled for plain x86-64: **D** (`duckdb-101` + `croaring-025`). Gain over A 2357x, B 389x, C 3.6x, E 511x, F 2.5x.
  - Compiled with AVX-512 allowed: **F** (`croaring-008` + `duckdb-101`). Gain over A 3414x, B 576x, C 2.5x, D 1.50x, E 741x.
    - If the ids themselves are needed and not only how many there are: **D** (`duckdb-101` + `croaring-025`). Gain over A 2270x, B 383x, C 1.65x, E 493x.
- shape: both thin (about 1 id in 500): **F** (`croaring-008` + `duckdb-101`). Gain over A 3.4-10x, B 3.3-10x, C 1.35-1.93x, D 1.36-1.93x, E 0.96-2.9x.
  - If the ids themselves are needed and not only how many there are:
    - Compiled for plain x86-64: **E** (`croaring-003`). Gain over A 3.5x, B 3.4x, C 1.41x, D 1.42x.
      - If the storage order is given: **C** (`duckdb-101`). Gain over A 2.5x, B 2.4x, D 1.01x.
    - Compiled with AVX-512 allowed: **C** (`duckdb-101`). Gain over A 5.4x, B 5.2x, D 1.00x, E 1.48x.
- shape: one set about 1,000 times smaller: **F** (`croaring-008` + `duckdb-101`). Gain over A 1.80-750x, B 1.77-8.1x, C 1.40-2.4x, D 1.40-2.3x, E 2.6-9.3x.
  - If the ids themselves are needed and not only how many there are: **C** (`duckdb-101`). Gain over A 1.28-318x, B 1.27-3.4x, D 0.96-1.01x, E 1.84-3.9x.
- Anything else: **D** (`duckdb-101` + `croaring-025`), the best over all measured cases without special needs. Gain over A 1.28-4907x.

## Notes

- See the path `ids-in-any-of-two-large-sets` for the union.
- See the path `ids-in-the-first-set-only` for the difference.
- See the path `two-sets-with-a-common-member` if it is enough to know whether there is a common id.
- See the path `one-set-inside-another` if you only ask whether all members of one hash set are in the other.
- See the path `paged-set-inside-another` if you only ask whether all ids of one paged set are in the other.
- A bucket that ends up empty must be left out, or the next operation walks it for nothing.
- A bitmap for a bucket with a few ids wastes memory; mixed sets keep thin buckets as short lists.
