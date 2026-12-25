# Room found by cleaning pages

Problem: No free block of memory is large enough; decide which pages to clean of dead objects before the program goes on.

Search words: lazy sweep, garbage collector, compaction, fragmentation

## Versions

- **A**: all pages are cleaned at the first miss
- **B**: pages are cleaned in the order of the list until one has room
- **C** `kafka-138`: the page with the fewest living words is cleaned first, until one has room
- **D** `jemalloc-146`: the page with the most living words is cleaned first
- **E** `rocksdb-027`: always 8 pages in the order of the list, even if an earlier one had room; if none has, a new page is taken. Not if the program must not take new pages from the system.
- **F** `v8-045` + `kafka-138`: at most 8 pages, those with the fewest living words first, then a new page is taken. Not if the program must not take new pages from the system.

## Go straight to

- use: all of the work counts; shape: some pages are nearly empty (fewest units): **C** (`kafka-138`). Gain over A 10-11x, B 3.5-4.7x, D 9.0-9.1x, E 3.2-3.6x, F 0.99x.
- use: all of the work counts; shape: no page is nearly empty (fewest units): **F** (`v8-045` + `kafka-138`). Gain over A 3.1-7.2x, B 2.0-7.0x, C 1.42-7.0x, D 2.9-7.1x, E 1.14-1.72x.
  - If the program must not take new pages from the system: **C** (`kafka-138`). Gain over A 1.00-3.3x, B 1.00-1.43x, D 1.00-2.7x.
- use: the longest wait counts; shape: some pages are nearly empty (fewest units): **F** (`v8-045` + `kafka-138`). Gain over A 81-104x, B 5.8-7.2x, C 1.07-1.09x, D 25-32x, E 1.68-2.2x.
  - If the program must not take new pages from the system: **C** (`kafka-138`). Gain over A 74-98x, B 5.4-6.6x, D 23-30x.
- use: the longest wait counts; shape: every page is about half full (fewest units): **F** (`v8-045` + `kafka-138`). Gain over A 48-49x, B 5.6-6.2x, C 5.4-17x, D 16-18x, E 1.00-1.02x.
  - If the program must not take new pages from the system: **B**. Gain over A 7.8-8.8x, C 0.96-2.7x, D 2.7-3.3x.
- use: the longest wait counts; shape: all pages are nearly full (fewest units): **E** (`rocksdb-027`). Gain over A 48x, B 36-37x, C 41-44x, D 22-25x, F 1.00x.
  - If the program must not take new pages from the system: **D** (`jemalloc-146`). Gain over A 1.89-2.1x, B 1.47-1.58x, C 1.73-1.83x.

## Notes

- See the path `dead-objects-swept-into-free-lists` if all blocks of the heap are to be cleaned after the marking, in the pause or later.
- See the path `pages-to-fill-after-a-clean-up` if the pages are cleaned already, and one is chosen for new objects.
- See the path `longest-pause-of-a-collector` if the marking itself makes the program wait.
- See the path `cleaning-paid-by-those-who-take` if the question is when to clean: at a request, in a pause or behind a reserve.
- Nothing was timed: a model counted this, with 1 unit to clean a page and 0.3 units for a new page. If a new page costs more in your system, E and F lose some of their lead.
- C and F need the number of living words for each page. One in five of these numbers was old in the model.
- The pages that are left must be cleaned later in the background, or the memory grows.
- The requests took three tenths of the dead memory. If all pages are cleaned and none has room, A to D have to take a new page as well.
