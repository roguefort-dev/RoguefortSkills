# Heap from an unsorted array

Problem: Turn an unsorted array into a binary heap.

Search words: bottom-up, heapify, priority queue

## Versions

- **A**: every parent sinks into its place, from the last parent to the first, level after level
- **B** `cpython-088`: the same work in another order: a parent follows as soon as both of its children are done
- **C** `redis-136`: the order of A, and the grandchildren of a parent that comes later are asked for ahead
- **D**: the smaller child moves up until the bottom is reached, then the item climbs back to its place
- **E**: the items are pushed one after the other from the front
- **F**: the whole array is sorted

## Go straight to

- size: a million items and more; order: random or falling: **B** (`cpython-088`). Gain over A 0.94-1.84x, C 0.99-1.85x, D 1.10-1.88x, E 1.85-7.0x, F 4.0-8.2x.
- size: a million items and more; order: rising already: **A**. Gain over B 1.07-1.18x, C 1.10-1.14x, D 3.0-5.5x, E 1.16-1.35x, F 15-17x.
- size: up to about 30,000 items: **A**. Gain over B 1.05-1.29x, C 1.01-1.57x, D 1.03-3.9x, E 1.25-7.2x, F 2.6-16x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `items-taken-smallest-first-after-filling` if you want to know how to take the items out again.
- The time of all versions holds a copy of the array.
- Not exactly the same result: within the places inside the heap; A, B and C give the same array.
