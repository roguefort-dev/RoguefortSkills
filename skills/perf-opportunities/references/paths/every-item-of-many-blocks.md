# Every item of many blocks

Problem: Go over all items that lie in many blocks that each have their own length, and combine them into one result.

Search words: segmented iterator, fold, deque

## Versions

- **A**: a "next item" step that tests at every item whether the block has ended
- **B** `hashbrown-034`: the container has a loop of its own (such as fold): an outer loop over the blocks and a plain inner loop over the items
- **C**: the iterator of the library for nested lists (such as flatten) in an ordinary loop

## Go straight to

- size: blocks of about 100 items or more; use: the work can be done in vectors, such as a sum: **B** (`hashbrown-034`). Gain over A 6.2-11x, C 3.7-8.8x.
- size: blocks of about 100 items or more; use: each step needs the result of the one before: **A**. Gain over B 1.00x, C 0.99-1.00x.
- size: blocks of a few items: **A**. Gain over B 1.00-1.57x, C 0.80-1.74x. Slower than C in "20000 blocks of one: sum" (compiled with AVX-512).
- Anything else: **B** (`hashbrown-034`), the best over all measured cases without special needs. Gain over A 0.64-11x. Slower than A in "20000 blocks of 0 to 4: a chain over all items" (compiled with AVX-512).

## Notes

- See the path `nth-and-count-over-blocks` if only the n-th item is wanted.
- B always goes to the end. A loop that can stop early needs A or C.
- The sum was timed with whole numbers. With floats a compiler may not change the order of the additions, so B gains less.
