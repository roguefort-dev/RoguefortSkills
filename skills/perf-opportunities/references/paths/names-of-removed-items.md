# Names of removed items

Problem: Items are removed; remove also all names that belong to them from one long list of names. All removed items are known at once.

## Versions

- **A**: for each removed item a pass over all names
- **B** `envoy-011`: the removed items go into a hash set; one pass over all names
- **C** `envoy-011` + `curl-015`: the same with a bit for each item instead of the set. Not if the items have no small numbers of their own.
- **D** `pcsx2-147`: a hash map leads from each item to its names
- **E** `pcsx2-147`: an array holds the first name of each item, and each name links to the next one of its item. Not if the items have no small numbers of their own.

## Go straight to

- size: a few hundred items; rate: about 1 in 100 removed:
  - Compiled for plain x86-64: **C** (`envoy-011` + `curl-015`). Gain over A 1.15x, B 1.78x, D 45x, E 3.3x.
    - If the items have no small numbers of their own: **A**. Gain over B 1.54x, D 39x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.64x, C 0.96x, D 42x, E 3.5x.
- size: thousands of items, or a few hundred of which many are removed: **C** (`envoy-011` + `curl-015`). Gain over A 17-363x, B 2.1-5.6x, D 16-99x, E 1.55-8.3x.
  - If the items have no small numbers of their own: **B** (`envoy-011`). Gain over A 4.4-69x, D 6.1-38x.
- Anything else: **B** (`envoy-011`), the best over all measured cases without special needs.

## Notes

- See the path `names-of-items-removed-one-at-a-time` if the names must be gone after each single removal.
- The time to make the set, the bits, the map or the links from the list is in the numbers. A program that keeps the map or the links all the time saves that time here, but pays with each new name.
