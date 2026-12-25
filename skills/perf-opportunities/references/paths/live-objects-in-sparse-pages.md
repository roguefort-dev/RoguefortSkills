# Live objects in sparse pages

Problem: Move the living objects of a heap out of nearly empty pages, so that pages become free.

Search words: compaction, defragmentation, fragmentation, evacuation, slab

## Versions

- **A**: all living objects are copied into new pages
- **B** `redis-101`: objects move out of pages that are less than half full
- **C** `redis-101`: objects move out of pages that are less than 80% full
- **D** `redis-101`: objects move out of pages that are less full than the average, in several passes
- **E** `jemalloc-146`: the pages are ordered once by use; objects of the emptiest move into the fullest that have room

## Go straight to

- use: the time counts: **E** (`jemalloc-146`). Gain over A 1.92-5.0x, B 3.8-6.1x, C 3.7-6.8x, D 3.9-11x.
- use: the pages that stay count (fewest pages): **A**. Gain over B 1.00-1.05x, C 1.00-1.05x, D 1.00x, E 1.00x.

## Notes

- See the path `page-for-a-new-object` if the question is where new objects go.
- See the path `pages-to-fill-after-a-clean-up` if objects cannot be moved.
- Every pointer to an object that moves must be found and changed. A needs room for all living objects a second time.
