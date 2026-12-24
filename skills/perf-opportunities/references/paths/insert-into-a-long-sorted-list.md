# Insert into a long sorted list

Problem: Insert keys into a long sorted list.

## Versions

- **A**: one array: search, then move all entries behind the place
- **B** `sqlite-005`: the end is tried first
- **C**: a chain of blocks of about 128 entries, end tried first
- **D** `redis-015`: blocks of 128 entries below an index
- **E** `redis-015`: a B-tree from the library
- **F**: a batch inserted key by key
- **G** `croaring-009`: a batch: blocks moved once, from the back
- **H** `croaring-029`: a batch: merged into a new array
- **I** `croaring-076`: a batch: old entries moved to the end of the buffer, then merged toward the front

## Go straight to

- keys come in rising order: **B** (`sqlite-005`). Faster than A 6.0-12x, C 3.5-6.3x, D 11-20x, E 12-15x.
- keys one at a time, 30,000 entries or more: **D** (`redis-015`). Faster than A 19-251x, B 19-248x, C 6.9-169x, E 1.61-4.1x.
- keys one at a time, about 1,000 entries: **E** (`redis-015`). Faster than A 1.73-1.83x, B 1.75-1.85x, C 1.1-1.12x, D 1.15-1.16x. Reading the whole list takes 1.5 to 3.5x as long as with an array or blocks.
- a batch of 1/16 of the list or more: **I** (`croaring-076`). Faster than F 1.42-165x, G 0.95-8.9x, H 0.97-1.19x.
- a batch of a few keys: **G** (`croaring-009`). Faster than F 1.07-8.0x, H 4.6-31x, I 4.6-26x.
