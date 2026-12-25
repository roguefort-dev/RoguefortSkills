# Insert into a long sorted list

Problem: Insert keys one at a time into a long sorted list.

Search words: b-tree, skip list, memmove

## Versions

- **A**: one array: search, then move all entries behind the place
- **B** `sqlite-005`: the end is tried first
- **C**: a chain of blocks of about 128 entries, end tried first
- **D** `redis-015`: blocks of 128 entries below an index
- **E** `redis-015`: a B-tree from the library

## Go straight to

- order: all keys come at the end: **B** (`sqlite-005`). Gain over A 5.7-11x, C 3.8-6.3x, D 11-20x, E 14-15x.
- size: about 1,000 entries; order: most keys come at the end, some not: **B** (`sqlite-005`). Gain over A 2.9x, C 2.4x, D 4.1x, E 4.4-4.5x.
- size: about 1,000 entries; order: keys in random places: **E** (`redis-015`). Gain over A 1.86-1.88x, B 1.74x, C 1.10-1.12x, D 1.16x.
- size: 30,000 entries or more; order: keys in random places, or most but not all at the end: **D** (`redis-015`). Gain over A 2.2-276x, B 1.80-277x, C 0.87-186x, E 0.93-2.6x. Slower than C in "one at a time into 30000, 15 of 16 at the end" (compiled for plain x86-64).
- use: the whole list is read far more often than changed: **A**. Gain over B 0.99-1.00x, C 0.98-1.00x, D 0.99-1.00x, E 1.46-1.83x. All arrays and blocks are equal here, only the B-tree is slower.
- Anything else: **D** (`redis-015`), the best over all measured cases without special needs. Gain over A 0.44-276x. Slower than A in "one at a time into 30000, all at the end" (compiled for plain x86-64).

## Notes

- See the path `insert-a-sorted-batch-into-a-sorted-list` if several keys are at hand at once.
- A key that is already there is not entered again.
- C, D and E do not give the entry at a position directly.
