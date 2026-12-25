# List for each level of a recursion

Problem: Fill a list for each part during a recursive walk.

Search words: small vector, scratch

## Versions

- **A**: a new list for each part
- **B** `redis-084`: one list is kept for each depth, emptied and used again
- **C** `redis-084`: one list for all levels; each level appends behind the others and cuts the list to its old length on return

## Go straight to

- size: any: **C** (`redis-084`). Gain over A 5.0-26x, B 1.11-1.63x.

## Notes

- See the path `loops-in-nested-references` if the question is how the walk notices a loop.
