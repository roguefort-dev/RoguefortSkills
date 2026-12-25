# Names left over after crossing out

Problem: Take a list of existing names and a list of wanted ones; return the existing names that nobody wants, sorted.

Search words: anti-join, set difference

## Versions

- **A**: the existing names go into an ordered tree, the wanted ones are taken out
- **B** `dolphin-055`: the same with a hash set; what is left is sorted
- **C** `mold-015`: the wanted names go into a hash set; existing names that are not in it are collected and sorted
- **D** `rocksdb-004`: the existing names are sorted; each wanted name is searched in them by halving and crossed out
- **E** `kafka-011` + `tigerbeetle-016`: both lists are sorted, then one walk goes over both

## Go straight to

- size: about a dozen names: **C** (`mold-015`). Gain over A 1.26-1.77x, B 0.99-1.15x, D 0.96-1.91x, E 0.70-1.51x. Slower than E in "12 files, 50% left over, both sorted" (compiled with AVX-512).
- size: hundreds of names and more; order: the lists come in any order: **C** (`mold-015`). Gain over A 2.4-7.0x, B 0.89-1.15x, D 2.2-8.1x, E 1.78-5.0x. Slower than B in "300 files, 50% left over, any order" (compiled with AVX-512).
- size: hundreds of names and more; order: both lists come sorted: **C** (`mold-015`). Gain over A 1.49-2.5x, B 1.04-2.1x, D 2.2-4.0x, E 0.78-1.21x. Slower than E in "20000 files, 1% left over, both sorted" (compiled with AVX-512).
- Anything else: **C** (`mold-015`), the best over all measured cases without special needs. Gain over A 1.26-7.0x.

## Notes

- See the path `take-excluded-ids-out` if both lists are sorted whole numbers.
- If an existing name can stand twice in its list, the results differ: the tree and the set of existing names return it once, the others twice, and the search by halving crosses out only one of the two.
- Read the list of existing names before new ones can be added, or fresh files are taken for unwanted ones.
