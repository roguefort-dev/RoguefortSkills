# Names left over after crossing out

Problem: Take a list of existing names and a list of wanted ones; return the existing names that nobody wants, sorted.

## Versions

- **A**: the existing names go into an ordered tree, the wanted ones are taken out
- **B** `dolphin-055`: the same with a hash set; what is left is sorted
- **C** `mold-015`: the wanted names go into a hash set; existing names that are not in it are collected and sorted
- **D** `rocksdb-004`: the existing names are sorted; each wanted name is searched in them by halving and crossed out
- **E** `kafka-011` + `tigerbeetle-016`: both lists are sorted, then one walk goes over both

## Go straight to

- size: about a dozen names: **E** (`kafka-011` + `tigerbeetle-016`). Gain over A 1.18-1.83x, B 1.35-2.9x, C 1.28-2.6x, D 1.14-1.77x.
- size: hundreds of names and more; order: the lists come in any order: **C** (`mold-015`). Gain over A 1.58-3.7x, B 0.95-1.14x, D 1.41-4.3x, E 1.15-2.5x.
- size: hundreds of names and more; order: both lists come sorted: **E** (`kafka-011` + `tigerbeetle-016`). Gain over A 1.78-2.7x, B 1.89-3.2x, C 1.78-2.4x, D 2.2-4.8x.
- Anything else: **E** (`kafka-011` + `tigerbeetle-016`), the best over all measured cases without special needs.

## Notes

- If an existing name can stand twice in its list, the results differ: the tree and the set of existing names return it once, the others twice, and the search by halving crosses out only one of the two.
- Read the list of existing names before new ones can be added, or fresh files are taken for unwanted ones.
