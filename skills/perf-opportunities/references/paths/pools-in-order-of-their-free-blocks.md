# Pools in order of their free blocks

Problem: Blocks are always taken from the pool that has the fewest free ones, so the pools must stay in this order while blocks come and go.

Search words: arena, bucket, pymalloc, linked list

## Versions

- **A**: a list in order; a pool that gets a block back walks past all pools with fewer free blocks
- **B** `cpython-003`: a list in order, and for each number of free blocks the last pool that has it; the pool goes right behind that one
- **C** `cpython-003`: an array in order, and for each number the place where it ends; the pool changes places with the last one of its number
- **D** `caffeine-005`: a list for each number of free blocks, and a word with a bit for each list that is not empty. Not if a pool can have more than 63 blocks.
- **E**: no order: a block that comes back only raises a number; when a block is taken, the numbers of all pools are searched

## Go straight to

- use: blocks are taken and given back in turn: **C** (`cpython-003`). Gain over A 1.14-2.4x, B 1.18-1.22x, D 1.27-1.39x, E 3.2-13x.
- use: blocks only come back for a long time, and none is taken: **E**. Gain over A 28-1291x, B 8.3-12x, C 3.4-4.5x, D 5.7-11x.
- Anything else: **C** (`cpython-003`), the best over all measured cases without special needs. Gain over A 1.14-324x.

## Notes

- See the path `least-used-entry-of-a-table` if the entries of a cache are ordered by their number of uses.
- See the path `page-for-a-new-object` if the rule for the choice is open.
- The version without order has its whole cost in the step that takes a block. The second case has no such step, so do not choose it if blocks are also taken.
- The time to put the pools in order at the start is not measured.
- All versions expect that at least one pool has a free block when one is taken; test for that first.
- Not exactly the same result: within which of several pools with equally many free blocks is taken.
