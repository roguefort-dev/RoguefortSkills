# Set cleared for each scan

Problem: Collect numbers in a set, without duplicates, visit all members, and start again with an empty set.

Search words: sparse set, visited set

## Versions

- **A**: one bit for each possible number; each round clears all words and reads all words
- **B** `pebble-041` + `jemalloc-002`: a second bitmap says which words are not zero; clearing and visiting follow it
- **C** `vectorscan-056`: three levels of bitmaps: a bit above says that the word below it is valid. Only the top word is cleared; a word is cleared when its bit above is set for the first time
- **D** `sqlite-052`: a round number beside each word; a word with an old number counts as zero. Takes more memory.
- **E** `meshopt-009`: a list of the members beside the bits; it is visited and used for clearing. Not if the members must come in rising order.
- **F** `entt-049`: a dense list of members and, for each possible number, its place in the list; nothing is cleared. Not if the members must come in rising order. Takes more memory.

## Go straight to

- size: 3 of 256 numbers: **E** (`meshopt-009`). Gain over A 1.74-1.88x, B 1.38-1.61x, C 2.3-2.4x, D 2.5-3.0x, F 1.23-1.25x.
  - If the members must come in rising order: **B** (`pebble-041` + `jemalloc-002`). Gain over A 1.16-1.26x, C 1.45-1.76x, D 1.84-1.85x.
- size: 5 of 4,096, or 5 to 200 of 262,144 numbers, spread out: **E** (`meshopt-009`). Gain over A 4.0-94x, B 1.11-8.9x, C 1.43-3.4x, D 4.3-73x, F 1.28-2.9x.
  - If the members must come in rising order: **C** (`vectorscan-056`). Gain over A 2.1-63x, B 0.75-6.0x, D 2.2-49x. Slower than B in "4096 numbers, 5 added: ns per scan" (compiled with AVX-512).
- size: 200 of 262,144 numbers, close together: **B** (`pebble-041` + `jemalloc-002`). Gain over A 3.0-3.6x, C 1.21-1.29x, D 2.9-3.2x, E 1.13-1.25x, F 1.32-1.50x.
- size: 100 of 256, 1,000 of 4,096 or 50,000 of 262,144 numbers: **A**. Gain over B 1.14-1.23x, C 1.63-1.81x, D 1.29-1.75x, E 1.28-2.0x, F 2.1-3.7x.
- Anything else: **B** (`pebble-041` + `jemalloc-002`), the best over all measured cases without special needs. Gain over A 0.81-11x. Slower than A in "262144 numbers, 50000 added: ns per scan" (compiled with AVX-512).

## Notes

- See the path `clear-reused-hash-set` if the members are no small whole numbers.
- See the path `nodes-seen-in-one-search` if the set only answers whether a number was seen.
- The tree of C as measured has three levels and holds at most 262,144 numbers.
- When the round number of D wraps, clear all of them once.
- F needs 4 bytes for each possible number, not only for the members.
- As many questions whether a number is in the set as insertions are in the times.
- Not exactly the same result: within the order of the visit: E and F visit the members in the order of insertion, the others in rising order.
