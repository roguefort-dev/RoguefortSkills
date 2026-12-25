# Every object found through a tree

Problem: Objects are found by key through a tree, and now and then a pass needs all of them.

Search words: iterate, linked list, b-tree, side list

## Versions

- **A**: the pass walks the whole tree
- **B** `croaring-073`: the objects also stand in a flat array of slots with their kinds; leaves hold the slot number, freed slots stay empty
- **C** `nats-010`: a flat list of all objects is made at the first pass after a removal; objects that are added are appended

## Go straight to

- rate: many passes between two removals; size: up to 4,096 objects: **C** (`nats-010`). Gain over A 5.5-150x, B 1.10-23x.
- rate: many passes between two removals; size: 300,000 objects: **B** (`croaring-073`). Gain over A 4.5-5.0x, C 1.32-1.36x.
- rate: a removal before each pass: **B** (`croaring-073`). Gain over A 4.0-9.3x, C 3.9-9.5x.
- use: objects come and go, hardly ever a pass: **A**. Gain over B 1.51-2.6x, C 0.98-1.10x.
- Anything else: **B** (`croaring-073`), the best over all measured cases without special needs. Gain over A 0.38-9.5x. Slower than A in "300,000 objects: only remove and put back, no pass" (compiled for plain x86-64).

## Notes

- The passes see the objects in another order in each version. Here they add up, so the order does not matter.
- In B tree and array must be changed together; compact the array when most slots are empty.
- Appending an object to the list of C while the list is there was not timed.
