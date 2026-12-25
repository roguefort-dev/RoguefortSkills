# Ids in the first set only

Problem: Take the ids of a second large set out of a first one; both are bitmaps of 65,536 bits behind sorted bucket numbers.

Search words: roaring, difference, and-not

## Versions

- **A**: each id of the second set is looked up in the first one and taken out
- **B** `dolphin-302`: the smaller of the two sets is walked: ids of the first are asked in the second, or ids of the second are taken out
- **C** `duckdb-101`: the bucket numbers are walked like a merge; in equal buckets whole words are combined

## Go straight to

- shape: any: **C** (`duckdb-101`). Gain over A 1.14-8383x, B 1.15-677x.

## Notes

- See the path `ids-in-both-of-two-large-sets` for the ids in both sets.
- See the path `ids-in-any-of-two-large-sets` for the union.
- If the second set is a plain list of a few ids, walk it (A).
- The stored number of ids in each bucket must be counted again.
- A bucket that ends up empty should be taken out afterwards, or the next operation walks it for nothing.
