# Place in the list of recent values

Problem: Write each value as its place in the list of recently used values, then move it to the front.

Search words: move to front, mtf, entropy coding, rank

## Versions

- **A**: the list is searched from the front one by one, then the part before the place is shifted
- **B**: the same list, but 16 values are compared at once
- **C** `redis-005`: a balanced tree in the order of the last use, with the size of each subtree. Not if the values are not small numbers that can be the index of a table.
- **D** `redis-022`: each step of the stream has a slot in a tree of partial sums, 1 in the slot of the last use of a value; the sum of the newer slots is the place. Not if the values are not small numbers that can be the index of a table. Not if the length of the stream has no known limit.
- **E** `redis-022`: the same with two slots for each value in use; the slots are numbered anew when they are used up. Not if the values are not small numbers that can be the index of a table.
- **F**: the list is kept in blocks of up to 128 values, a table tells the block of each value, and only blocks are shifted. Not if the values are not small numbers that can be the index of a table.

## Go straight to

- size: about 30 different values: **A**. Gain over B 1.42-1.45x, C 3.9-4.1x, D 1.40-1.91x, E 1.48-1.82x, F 1.29-1.42x.
- size: about a thousand different values or more: **D** (`redis-022`). Gain over A 2.1-130x, B 1.40-47x, C 3.4-4.9x, E 1.10-1.77x, F 1.15-1.69x.
  - If the values are not small numbers that can be the index of a table: **B**. Gain over A 1.53-2.8x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.69-2.8x. Slower than A in "30 different values, soon again, mean place 7" (compiled with AVX-512).

## Notes

- The tree of D grows with the length of the stream, 4 bytes for each step. Streams of 20,000 values were timed; with millions the tree no longer fits the inner caches, which was not timed. E does not grow.
