# Names of items removed one at a time

Problem: Items are removed one at a time; after each one all names that belong to it must be gone from a long list.

## Versions

- **A**: a pass over all names
- **B** `pcsx2-147`: a hash map leads from the item to its names
- **C** `pcsx2-147`: an array holds the first name of each item, and each name links to the next one of its item. Not if the items have no small numbers of their own.
- **D**: a pass over all names for each removed item, which only marks the places as empty; the list is closed up once at the end
- **E** `meshopt-078`: a second list of places, sorted by item; the range of an item is found by halving

## Go straight to

- size: a few hundred items; rate: about 1 in 100 removed: **A**. Gain over B 36-41x, C 1.27-1.46x, D 1.14-2.2x, E 8.9-9.3x.
- size: hundreds of thousands of items: **C** (`pcsx2-147`). Gain over B 9.9-18x, E 4.4-5.1x.
  - If the items have no small numbers of their own: **E** (`meshopt-078`). Gain over B 2.2-3.7x.
- size: about 10,000 items, or a few hundred of which many are removed: **C** (`pcsx2-147`). Gain over A 9.0-146x, B 12-48x, D 11-346x, E 4.5-11x.
  - If the items have no small numbers of their own: **E** (`meshopt-078`). Gain over A 1.51-31x, B 2.7-4.4x, D 1.56-77x.
- Anything else: **E** (`meshopt-078`), the best over all measured cases without special needs.

## Notes

- See the path `names-of-removed-items` if all removed items are known together.
- All versions but the first only mark the places and close up the list at the end; until then every reader must skip the marks.
- The sorted second list must be made again when names are added; it is for lists that mostly shrink.
- The time to make the map, the links or the sorted list is in the numbers, shared by all removals.
- Look at the machine code if you mark places in a build with AVX-512: the compiler can turn that loop into vectors with masked writes, which take much longer than a loop with a branch.
