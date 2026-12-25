# Objects that reach into the next page

Problem: A table names the first object of each page; visit every object that touches one of the changed pages.

Search words: card table, remembered set, dirty card

## Versions

- **A**: for each changed page all objects that touch it are visited, so an object over several pages is visited several times
- **B** `dotnet-037`: the end of the last visited object is kept, and objects that begin before it are left out. Not if the changed pages do not come in rising order.
- **C** `haproxy-013`: neighbouring changed pages are joined to one range first. Not if the changed pages do not come in rising order.
- **D** `sqlite-052`: each object has a number of the round in which it was visited last

## Go straight to

- shape: only objects much smaller than a page: **A**. Gain over B 0.88-1.02x, C 0.82-1.01x, D 0.90-1.13x. Slower than B in "128 KB, small objects, 90% of the pages" (compiled with AVX-512), C in "65536 KB, small objects, 90% of the pages" (compiled for plain x86-64), D in "128 KB, small objects, 90% of the pages" (compiled with AVX-512).
- shape: some or all objects are longer than a page: **D** (`sqlite-052`). Gain over A 1.07-151x, B 0.95-1.05x, C 1.05-24x.
- Anything else: **D** (`sqlite-052`), the best over all measured cases without special needs. Gain over A 0.88-151x. Slower than A in "65536 KB, small objects, 90% of the pages" (compiled for plain x86-64).

## Notes

- See the path `flags-of-changed-parts` if the flags themselves are written and collected.
- See the path `places-in-old-pages-to-look-at-again` if single slots are noted, not pages.
- If a second visit changes the result, as with a sum or a count, only B and D are right. C still visits an object twice that lies over a gap between two ranges.
- D needs a number for each object. Clear them all once when the number of the round wraps around.
