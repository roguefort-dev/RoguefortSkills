# Page for a new object

Problem: Choose the page for a new object while objects come and go and their number stays the same.

Search words: slab, fragmentation, allocator, best fit, fullest

## Versions

- **A**: the page that was full until a place in it was freed last (a stack of the pages with room)
- **B** `jemalloc-146`: the lowest page that has room, found through a word of bits for 64 pages

## Go straight to

- use: the time counts: **A**. Gain over B 1.33-2.3x.
- use: the pages that stay count (fewest pages): **A**. Gain over B 1.00x.

## Notes

- See the path `pages-to-fill-after-a-clean-up` if the free places come from a clean-up of all pages at once.
- See the path `pools-in-order-of-their-free-blocks` if the rule is settled that the fullest page is taken, and the order of the pages must be kept while blocks come and go.
- The number of living objects stayed the same in the measurement; when it falls, the lowest page lets the last pages become empty.
