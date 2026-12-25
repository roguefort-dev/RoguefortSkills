# Names of items removed one at a time

Problem: Items are removed one at a time; after each one all names that belong to it must be gone from a long list.

Search words: linked list, bulk delete

## Versions

- **A**: a pass over all names
- **B** `pcsx2-147`: a hash map leads from the item to its names
- **C** `pcsx2-147`: an array holds the first name of each item, and each name links to the next one of its item. Not if the items have no small numbers of their own.
- **D**: a pass over all names for each removed item, which only marks the places as empty; the list is closed up once at the end
- **E** `meshopt-078`: a second list of places, sorted by item; the range of an item is found by halving

## Go straight to

- size: a few hundred items; rate: about 1 in 100 removed: **A**. Gain over B 38-41x, C 1.36-1.42x, D 1.14-2.2x, E 8.9x.
- size: hundreds of thousands of items: **C** (`pcsx2-147`). Gain over B 9.7-17x, E 4.5-5.0x.
  - If the items have no small numbers of their own: **E** (`meshopt-078`). Gain over B 2.2-3.6x.
- size: about 10,000 items, or a few hundred of which many are removed: **C** (`pcsx2-147`). Gain over A 10-150x, B 13-53x, D 11-400x, E 4.7-12x.
  - If the items have no small numbers of their own: **E** (`meshopt-078`). Gain over A 1.55-32x, B 2.7-4.5x, D 1.54-80x.
- Anything else: **E** (`meshopt-078`), the best over all measured cases without special needs. Gain over A 0.11-32x. Slower than A in "300 items, 3 removed one at a time" (compiled with AVX-512).

## Notes

- See the path `names-of-removed-items` if all removed items are known together.
- All versions but the first only mark the places and close up the list at the end; until then every reader must skip the marks.
- The sorted second list must be made again when names are added; it is for lists that mostly shrink.
- The time to make the map, the links or the sorted list is in the numbers, shared by all removals.
- Look at the machine code if you mark places in a build with AVX-512: the compiler can turn that loop into vectors with masked writes, which take much longer than a loop with a branch.
