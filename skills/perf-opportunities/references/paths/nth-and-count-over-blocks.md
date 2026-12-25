# Nth and count over blocks

Problem: Find the n-th item when the items lie in many blocks that each have their own length.

Search words: fenwick, chunked, rank

## Versions

- **A**: the items are stepped through one by one until the n-th is reached
- **B** `abseil-014`: whole blocks are skipped by their lengths, then the place in the last block is used
- **C** `box2d-067`: a table with the first number of each block; a binary search in it
- **D** `redis-005`: a table with the sum of the lengths of each 32 blocks; first the sums are skipped, then the lengths

## Go straight to

- size: about 8 blocks: **B** (`abseil-014`). Gain over A 3837-3901x, C 1.65x, D 1.06-1.07x.
- size: 400 blocks or more: **C** (`box2d-067`). Gain over A 280-1311x, B 9.4-191x, D 1.10-7.6x.
- Anything else: **C** (`box2d-067`), the best over all measured cases without special needs. Gain over A 280-2363x.

## Notes

- See the path `number-of-items-in-many-blocks` if only the number of items is wanted.
- See the path `every-item-of-many-blocks` if a loop goes over all items.
- See the path `rank-in-an-ordered-set` if the items are kept in order and a key is given or wanted.
- The tables of C and D must be corrected when a block changes its length. In C that touches every later entry, in D only one sum.
- Check that n is smaller than the number of items.
