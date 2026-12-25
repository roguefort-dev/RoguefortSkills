# Dead objects swept into free lists

Problem: After marking, make the dead objects of all blocks of a heap free for new ones.

Search words: sweep, garbage collector, free list

## Versions

- **A**: all blocks are swept in the pause: dead objects are cleared and linked into a free list
- **B** `sqlite-114` + `mesen2-007`: the same, with a sweep built for each object size and chosen once for a block
- **C** `dotnet-053`: the pause only notes that blocks need a sweep; a block is swept when someone allocates from it
- **D** `dotnet-053` + `sqlite-114` + `mesen2-007`: swept at the first use, with the routine for the object size
- **E** `jemalloc-003`: no list: new objects take their places straight from the words of the marks and are cleared then

## Go straight to

- use: marking has ended and new objects take 5% to all of the dead places: **E** (`jemalloc-003`). Gain over A 1.65-85x, B 0.98-75x, C 1.05-4.5x, D 0.73-3.8x. Slower than D in "32 MB of 256-byte objects, 20% alive: whole round, 100% of the dead used" (compiled for plain x86-64).

## Notes

- See the path `longest-pause-of-a-collector` if the longest pause of the program counts, marking included.
- See the path `room-found-by-cleaning-pages` if the program needs a large free block now, and the pages can be cleaned in any order.
- C, D and E do almost nothing in the pause; A and B sweep every block in it.
