# Sorted id lists joined into one

Problem: Join many sorted lists of ids of very different length into one sorted list.

Search words: k-way merge, posting list, union

## Versions

- **A**: all lists are written one behind the other and sorted
- **B** `dragonfly-013`: the lists are merged in pairs between two buffers, short ones first, until one is left
- **C** `dragonfly-013`: the same merge without a branch on the comparison: the first 16 bytes of both ids are compared as one number, which picks the entry and moves both places on

## Go straight to

- size: 5 to 400 lists: **C** (`dragonfly-013`). Gain over A 1.51-3.7x, B 1.05-1.41x.

## Notes

- See the path `id-in-one-of-many-packs` for the search in the list.
- B and C need memory for a second copy of all ids; the two buffers change places after each round.
- C must compare the whole ids when the first 16 bytes are equal.
