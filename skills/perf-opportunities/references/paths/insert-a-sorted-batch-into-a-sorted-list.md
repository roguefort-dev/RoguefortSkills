# Insert a sorted batch into a sorted list

Problem: Put a sorted batch of keys into a long sorted array.

Search words: backward, gap buffer, galloping

## Versions

- **A**: key by key, each with a search and a move of all entries behind it
- **B** `croaring-009`: a search for each key from the back, the block behind it moved once to its last place
- **C** `croaring-029`: both merged into a new array. Takes more memory.
- **D** `croaring-076`: old entries moved to the end of the buffer, then both merged toward the front

## Go straight to

- size: a batch of about 500 keys or more: **D** (`croaring-076`). Gain over A 9.5-143x, B 1.17-8.1x, C 0.96-1.16x.
- size: a batch of up to about 100 keys: **B** (`croaring-009`). Gain over A 1.07-8.2x, C 1.04-36x, D 1.05-27x.
- Anything else: **B** (`croaring-009`), the best over all measured cases without special needs. Gain over A 1.07-43x.

## Notes

- See the path `insert-into-a-long-sorted-list` if keys come one at a time.
- Each key may stand only once in the batch: B, C and D would enter repeats.
