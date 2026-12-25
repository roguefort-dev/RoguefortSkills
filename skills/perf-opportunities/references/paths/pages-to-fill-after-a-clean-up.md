# Pages to fill after a clean up

Problem: After a clean-up many pages have free places; choose the page that takes the next new objects.

Search words: slab, allocator, fragmentation, fullest first, sweep

## Versions

- **A**: the pages in the order of the list
- **B**: the emptiest page first
- **C** `jemalloc-146`: the fullest page first: the list is sorted after each clean-up
- **D** `jemalloc-146`: the pages are put into 8 groups by fullness, fullest group first
- **E** `jemalloc-139`: the page with the lowest number first
- **F** `mimalloc-002`: the fullest of the next 4 pages

## Go straight to

- size: any: **A**. Gain over B 1.09-1.39x, C 1.15-1.28x, D 1.04-1.10x, E 1.00-1.07x, F 1.11-1.24x.

## Notes

- See the path `page-for-a-new-object` if pages get free places all the time and not only at a clean-up.
- See the path `live-objects-in-sparse-pages` if objects may be moved.
- See the path `room-found-by-cleaning-pages` if the pages are not cleaned yet, and it is open which one to clean first.
- In the measured mixes of short and long lives, with up to about 300 pages, the number of pages held differs by a few percent on average, so the order of the list is good enough. Only the emptiest page first holds clearly more while the living set shrinks. Count the pages of your own program before you change it.
- Not exactly the same result: within the choice of the page: the objects lie at other places.
