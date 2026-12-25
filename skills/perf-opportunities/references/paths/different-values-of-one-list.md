# Different values of one list

Problem: List the different values of one list of 32-bit numbers.

Search words: distinct

## Versions

- **A**: a sorted copy, then equal neighbours are dropped
- **B** `mold-015`: a hash set that starts small and grows; its content is sorted only if the order counts
- **C** `mold-015`: the same set with room for all items from the start. Takes more memory.
- **D** `tantivy-073`: a hash set, until a bit for each possible value would take no more room; then the bits. Not if the largest value is not known.
- **E** `mold-015`: a sample of 512 items decides: sort if nearly all of them differ, else the hash set
- **F** `duckdb-001`: smallest and largest value first, then one bit for each number between them

## Go straight to

- use: sorted result; hits: about 100 different values, each many times: **B** (`mold-015`). Gain over A 3.1-7.6x, C 1.23-8.1x, D 0.91-1.04x, E 1.01-3.3x. If the values lie all over 32 bits, D never changes to bits and does the same work as B: take B then.
- use: sorted result; hits: a few values often, many values rarely; size: up to 100,000: **A**. Gain over B 1.31-1.60x, C 1.57-1.79x, D 1.28-1.59x, E 1.00-1.46x.
- use: sorted result; hits: a few values often, many values rarely; size: millions: **B** (`mold-015`). Gain over A 1.43-1.49x, C 2.0x, D 0.99x, E 1.00x.
- use: sorted result; hits: most values differ; shape: the range is about twice as large as the list: **F** (`duckdb-001`). Gain over A 6.1-11x, B 13-29x, C 9.8-21x, D 1.68-21x, E 6.0-11x.
- use: sorted result; hits: most values differ, or the list is sorted already; shape: values all over 32 bits: **A**. Gain over B 2.8-13x, C 2.2-16x, D 2.7-12x, E 0.99-1.11x.
- use: any order will do; hits: about 100 different values, or millions of items with many repeats: **B** (`mold-015`). Gain over A 1.76-7.6x.
- use: any order will do; hits: most values differ, or the list has only thousands of items: **A**. Gain over B 1.09-7.9x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `distinct-values-of-many-lists` if the values come from many short lists.
- F is only for a small range: set a limit, such as 32 bits of room for each item, and sort above it.
- The table marks an empty place with the value 0, so 0 needs a flag of its own.
- Not exactly the same result: within the order, where any order will do; the same list if a sorted one is asked for.
