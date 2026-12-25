# Two jobs with many running values

Problem: Run two jobs over the same range of items, each of which keeps several running values in vector registers.

Search words: loop fusion, loop fission, register pressure, spill

## Versions

- **A** `sqlite-014`: one loop that does both jobs for each item
- **B** `highway-035`: two loops, one after the other, each over the whole range
- **C** `highway-035`: two loops that take turns on pieces of 2,048 items

## Go straight to

- shape: both jobs together keep up to 8 vectors alive from item to item: **A** (`sqlite-014`). Gain over B 1.88-2.0x, C 1.68-1.91x.
- shape: both jobs together keep 16 vectors or more alive from item to item: **B** (`highway-035`). Gain over A 0.99-2.2x, C 0.99-1.21x.
- Anything else: **A** (`sqlite-014`), the best over all measured cases without special needs.

## Notes

- See the path `list-between-two-loops` if the first loop writes a list that the second one reads.
- See the path `two-results-from-one-input` if the loops keep hardly any running values and write their results.
- Counted are the vectors that live from one item to the next; constants and the item itself need registers too. A processor with AVX2 has 16 vector registers, one with AVX-512 has 32: with 32 registers A and B took about the same time up to 24 vectors.
- Measured with 4 to 28 vectors, multiply-and-add on 8 floats (AVX2 and FMA), 4,096 and 8 million items, both jobs on one list or on a list each. C was never the fastest, not even where the list is larger than the cache.
- The loops can be joined or split only if neither job needs a result of the other. If the first writes a list that the second reads, `list-between-two-loops` has the times.
