# Groups refined by a key

Problem: Split a group of items into classes of items with an equal key.

Search words: bucket, equivalence

## Versions

- **A**: the first item left over is compared with all others; equal ones form a class; again for the rest
- **B**: the items are sorted, and the comparison reads the keys through the items
- **C** `golang-024`: pairs of key and item are made and sorted, then cut where the key changes
- **D** `mold-003`: a hash table gives each key the number of its class, then the items are put into place by counting
- **E** `mold-003`: the same, after a pass that looks for the first key that differs; without one nothing is moved

## Go straight to

- shape: all items have the same key: **E** (`mold-003`). Gain over A 1.31-1.93x, B 2.2-4.8x, C 1.62-3.2x, D 2.9-6.9x.
- size: about 8 items; shape: several classes: **A**. Gain over B 1.32-1.57x, C 0.93-1.07x, D 0.93-1.15x, E 1.03-1.27x.
- size: 1,000 items and more; shape: about 3 classes: **C** (`golang-024`). Gain over A 1.87-2.6x, B 1.78-1.86x, D 1.35-1.51x, E 1.36-1.51x.
- size: 1,000 items and more; shape: 30 classes and more: **D** (`mold-003`). Gain over A 4.2-23x, B 2.8-5.4x, C 0.98-1.68x, E 0.93-1.22x.
- Anything else: **E** (`mold-003`), the best over all measured cases without special needs. Gain over A 0.78-23x. Slower than A in "8 items, 4 classes" (compiled with AVX-512).

## Notes

- The key must be the whole thing that is compared. If it is only a short hash, items with an equal hash still have to be compared.
- B and C need keys with an order, D and E keys that can be hashed. D and E also need room for a table with at least two places for each item.
- Test for an empty group first: C and E do not expect it.
- Not exactly the same result: within the order of the classes, and the order of the items in a class.
