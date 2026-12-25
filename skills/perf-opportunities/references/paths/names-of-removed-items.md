# Names of removed items

Problem: Items are removed; remove also all names that belong to them from one long list of names. All removed items are known at once.

Search words: bulk remove, compact, retain

## Versions

- **A**: for each removed item a pass over all names
- **B** `envoy-011`: the removed items go into a hash set; one pass over all names
- **C** `envoy-011` + `curl-015`: the same with a bit for each item instead of the set. Not if the items have no small numbers of their own.
- **D** `pcsx2-147`: a hash map leads from each item to its names
- **E** `pcsx2-147`: an array holds the first name of each item, and each name links to the next one of its item. Not if the items have no small numbers of their own.

## Go straight to

- size: a few hundred items; rate: about 1 in 100 removed: **C** (`envoy-011` + `curl-015`). Gain over A 1.03-1.22x, B 1.68-1.81x, D 43-45x, E 3.4-3.7x.
  - If the items have no small numbers of their own: **A**. Gain over B 1.48-1.63x, D 37-42x.
- size: thousands of items, or a few hundred of which many are removed: **C** (`envoy-011` + `curl-015`). Gain over A 16-365x, B 2.2-5.6x, D 16-92x, E 1.63-6.3x.
  - If the items have no small numbers of their own: **B** (`envoy-011`). Gain over A 4.6-70x, D 5.8-42x.
- Anything else: **B** (`envoy-011`), the best over all measured cases without special needs. Gain over A 0.62-70x. Slower than A in "300 items, 3 removed at once" (compiled with AVX-512).

## Notes

- See the path `names-of-items-removed-one-at-a-time` if the names must be gone after each single removal.
- See the path `remove-many-from-an-ordered-list` if each entry of the list is a removed item itself.
- The time to make the set, the bits, the map or the links from the list is in the numbers. A program that keeps the map or the links all the time saves that time here, but pays with each new name.
