# Ranges of one set without another

Problem: Take one set of numbers away from another; both are sorted lists of separate ranges.

Search words: set difference, interval, sweep

## Versions

- **A**: a list of the gaps of the second set is made, then both lists are intersected
- **B** `redis-084`: the same, the list of the gaps keeps its memory from call to call
- **C** `kafka-011`: one walk through both lists; for each range of the first one, the walk through the second one starts again at the first range that can touch it
- **D** `kafka-011`: one walk with one place in each list, and room for the result reserved at the start
- **E** `kafka-011`: the ends of all ranges become events, which are sorted and counted
- **F** `croaring-003`: steps that double find the next range that can touch; ranges in between are copied as a block

## Go straight to

- order: ranges of both sets spread over the same numbers, or few ranges against many: **D** (`kafka-011`). Gain over A 1.04-8.0x, B 0.93-4.5x, C 0.88-3.1x, E 2.0-27x, F 0.93-3.1x. Slower than C in "1 without 1" (compiled for plain x86-64).
- order: thousands of ranges on each side, and those of the second set lie close together in a small part of the numbers: **F** (`croaring-003`). Gain over A 6.1-6.3x, B 5.7-6.0x, C 2.1x, D 1.40-1.75x, E 53x.
- Anything else: **D** (`kafka-011`), the best over all measured cases without special needs. Gain over A 1.04-8.0x.

## Notes

- See the path `take-excluded-ids-out` if both sets are lists of single ids.
- See the path `versions-inside-rejected-ranges` if one of the lists holds single numbers and not ranges.
- The lists must be sorted, and the ranges of one list must not overlap. If ranges of the first list touch each other, the version with events joins them, the others keep them apart: the same numbers, but another list.
