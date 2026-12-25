# Method of an object by class and name

Problem: Find the function for a class and a method name, where a class inherits from its parents.

Search words: method cache, inheritance

## Versions

- **A**: the table of the class is searched, then that of its parent, and so on
- **B** `supercollider-038`: one array in which the rows of all names lie over each other; name offset plus class gives the slot, and empty slots are tested. Not if classes or methods change while the program runs.
- **C** `supercollider-038` + `sqlite-103`: the same, but empty slots point to an entry that fails the usual test. Not if classes or methods change while the program runs.
- **D** `supercollider-038`: the same array, with the entries themselves in the slots instead of their addresses. Not if classes or methods change while the program runs.
- **E** `duckstation-099`: for each class a list of pages of 32 names; equal pages, mostly empty or inherited ones, are stored once. Not if classes or methods change while the program runs.
- **F**: a full table with a place for each class and name. Not if classes or methods change while the program runs. Takes more memory.
- **G**: a global cache of 4,096 places in front of the search
- **H**: a cache at each place of a call, for the class seen last

## Go straight to

- size: about 60 classes: **F**. Gain over A 18-21x, B 1.36-1.94x, C 1.26-1.71x, D 1.07-1.50x, E 1.23-1.33x, G 4.0-6.3x, H 8.4-20x.
  - If classes or methods change while the program runs: **G**. Gain over A 3.3-4.6x, H 1.39-5.0x.
- size: about 900 classes: **D** (`supercollider-038`). Gain over A 14-17x, B 1.19-1.55x, C 1.10-1.28x, E 0.89-1.19x, F 0.87-1.17x, G 7.0-14x, H 3.7-17x. Slower than E in "900 classes, 3600 names, all calls" (compiled for plain x86-64), F in "900 classes, 3600 names, all calls" (compiled for plain x86-64).
  - If classes or methods change while the program runs: **H**. Gain over A 0.97-4.0x, G 0.74-1.95x. Slower than G in "900 classes, 3600 names, places with many classes" (compiled with AVX-512).
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 1.19-4.6x.

## Notes

- See the path `method-called-on-an-object` if the call itself makes objects and lists.
- Classes and names must be small numbers without large gaps.
- The caches must be emptied when a class changes, and each thread needs its own or safe reads.
- The tables are built before; the time for that is not in the numbers.
