# Insert into a long sorted list

Problem: Insert keys one at a time into a long sorted list.

## Versions

- **A**: one array: search, then move all entries behind the place
- **B** `sqlite-005`: the end is tried first
- **C**: a chain of blocks of about 128 entries, end tried first
- **D** `redis-015`: blocks of 128 entries below an index
- **E** `redis-015`: a B-tree from the library

## Go straight to

- order: all keys come at the end: **B** (`sqlite-005`). Gain over A 6.0-12x, C 3.5-6.3x, D 11-20x, E 11-15x.
- size: about 1,000 entries; order: most keys come at the end, some not: **B** (`sqlite-005`). Gain over A 2.4-3.2x, C 2.4-2.5x, D 4.1-4.3x, E 4.6-4.7x.
- size: about 1,000 entries; order: keys in random places: **E** (`redis-015`). Gain over A 1.73-1.83x, B 1.75-1.85x, C 1.10-1.12x, D 1.15-1.16x.
- size: 30,000 entries or more; order: keys in random places, or most but not all at the end: **D** (`redis-015`). Gain over A 2.2-251x, B 1.81-248x, C 0.87-169x, E 0.95-4.1x. Slower than C in "one at a time into 30000, 15 of 16 at the end" (compiled with AVX-512).
- use: the whole list is read far more often than changed: **A**. Gain over B 1.00x, C 1.00-1.01x, D 0.99-1.00x, E 1.47-3.5x. All arrays and blocks are equal here, only the B-tree is slower.
- Anything else: **D** (`redis-015`), the best over all measured cases without special needs.

## Notes

- See the path `insert-a-sorted-batch-into-a-sorted-list` if several keys are at hand at once.
- A key that is already there is not entered again.
- C, D and E do not give the entry at a position directly.
