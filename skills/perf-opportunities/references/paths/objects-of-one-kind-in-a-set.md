# Objects of one kind in a set

Problem: List all objects of one kind out of a set of objects that is stored as bits.

Search words: set bits, type index, git

## Versions

- **A**: the bit of every object is tested, then its kind
- **B**: only the set bits are visited, and the kind of each one is tested
- **C** `mesen2-097`: a list of the objects for each kind; each object of the list is tested in the set
- **D** `git-034`: one set of bits for each kind; the two sets are joined with "and" word by word

## Go straight to

- size: any: **D** (`git-034`). Gain over A 2.2-3.9x, B 1.87-3.7x, C 1.04-1.18x.

## Notes

- See the path `objects-behind-some-but-not-others` if the set itself has to be found first.
- C and D need their lists or bits to be kept up to date when objects are added.
