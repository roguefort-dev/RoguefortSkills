# Events listed nearly in time order

Problem: Sort a linked list of events by time; events of the same time keep their order.

## Versions

- **A**: passes over the list that merge runs of 1, 2, 4 ... events
- **B** `csound-008`: smoothsort over an array of pointers to the events
- **C** `git-050`: the list is walked once; events go on a stack of runs, and two runs of equal size become one
- **D** `cpython-011`: parts of the list that are already sorted (or reversed) are found first and then merged from a stack
- **E** `git-050`: one walk asks whether the list is sorted already; if not, the stack of runs
- **F**: the times are copied beside the pointers, then the stable sort of the library
- **G** `highway-006`: time and place in the list are packed into one wide integer, these are sorted, then the events are linked again

## Go straight to

- order: random: **G** (`highway-006`). Gain over A 1.74-11x, B 2.5-7.3x, C 1.44-3.5x, D 1.41-3.6x, E 1.42-3.5x, F 1.13-1.47x.
- order: nearly sorted, reversed, or a few sorted lists one after another; size: up to thousands of events, or nodes that lie in memory in the order of the list: **D** (`cpython-011`). Gain over A 2.2-37x, B 1.02-39x, C 0.96-12x, E 0.90-6.0x, F 1.15-7.4x, G 1.32-11x. Slower than E in "100 events, sorted" (compiled for plain x86-64).
- order: sorted, or two sorted lists one after the other; size: hundreds of thousands of nodes scattered in memory: **D** (`cpython-011`). Gain over A 18-34x, B 1.90-5.4x, C 3.3-5.1x, E 1.00-3.6x, F 1.06-1.67x, G 1.54-1.79x.
- order: single events or blocks out of place, or reversed; size: hundreds of thousands of nodes scattered in memory: **G** (`highway-006`). Gain over A 9.4-11x, B 0.74-2.1x, C 1.27-1.97x, D 1.26-1.79x, E 1.27-1.95x, F 1.10-1.27x. Slower than B in "200000 events, nodes anywhere, 1% late" (compiled for plain x86-64).
- Anything else: **D** (`cpython-011`), the best over all measured cases without special needs.

## Notes

- See the path `linked-list-in-order` if the records are sorted by a name or a whole number and are not nearly in order.
- See the path `runs-of-uneven-length-merged` if the items stand in an array.
- See the path `sort-partly-ordered` if the keys stand in an array.
- Smoothsort does not keep the order of equal times by itself: compare the place in the list as well.
- G needs times that are not negative, and no version can sort a time that is not a number.
