# Lock and state around each item

Problem: A loop takes a lock and saves and restores a state for every single item.

Search words: hoist, loop-invariant, coarsen, mutex

## Versions

- **A**: lock, save, work, restore, unlock for each item
- **B** `dolphin-189`: lock and save once before the loop, restore and unlock once behind it. Not if others wait for the lock, or if something between two items must see the restored state.

## Go straight to

- size: any: **B** (`dolphin-189`). Gain over A 19-23x.
  - If others wait for the lock, or if something between two items must see the restored state: **A**.

## Notes

- Middle way: give the lock back after some hundred items.
