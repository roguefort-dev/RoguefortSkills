# Move ids to buckets by a far key

Problem: One pass of a distribution sort over ids: count the buckets, then move the ids; the bucket comes from data that lies elsewhere.

Search words: radix sort, scatter, counting sort

## Versions

- **A**: the bucket is worked out twice, once to count and once to move
- **B** `lucene-067`: the count writes the bucket of each entry to a small array, and the move reads it there
- **C** `meshopt-081`: one pass in the order of the id numbers copies the byte of each item to an array first; both loops read it there

## Go straight to

- size: up to about a million ids; shape: the bucket is a byte of a text elsewhere: **B** (`lucene-067`). Gain over A 1.10-1.73x, C 0.89-1.25x. Slower than C in "1000000 ids, a byte of a text" (compiled for plain x86-64).
- size: many millions of ids; shape: the bucket is a byte of a text elsewhere: **C** (`meshopt-081`). Gain over A 3.0x, B 1.40x.
- size: any; shape: the bucket is a digit of the number itself: **A**. Gain over B 1.09-1.26x.
- Anything else: **B** (`lucene-067`), the best over all measured cases without special needs. Gain over A 0.79-2.2x. Slower than A in "1000000 ids, a digit of the number itself" (compiled with AVX-512).

## Notes

- See the path `one-pass-of-a-byte-sort` if the sorted entries hold their keys themselves.
- The byte array for each id takes one byte for each entry while the pass runs.
- Copying in the order of the numbers needs ids without large gaps.
