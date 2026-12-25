# Sets that follow branches

Problem: Follow a set for each variable through a program with branches: each arm adds values to some sets, and the sets are joined where the arms meet.

Search words: definite assignment, dataflow, copy-on-write, undo

## Versions

- **A**: each arm gets a copy of all sets; at the end all sets are joined
- **B** `pebble-003`: each set is shared and has a reference count; a change makes a new set, and the join skips a variable whose two references are equal
- **C** `pebble-003` + `mgba-117`: the same, but a set that nobody else holds is changed in place
- **D** `pebble-003`: the list of references is also shared, in pieces of 16
- **E** `jpegturbo-009`: one state for the whole program; each change is noted and taken back at the end of an arm. Not if the states of two arms are needed at once, for instance on two threads.

## Go straight to

- rate: no change in an arm: **E** (`jpegturbo-009`). Gain over A 126-13956x, B 8.3-409x, C 8.9-485x, D 5.0-31x.
  - If the states of two arms are needed at once, for instance on two threads: **D** (`pebble-003`). Gain over A 25-476x, B 1.68-14x, C 1.79-17x.
- rate: 2 changes in an arm; size: 20 to 200 variables: **E** (`jpegturbo-009`). Gain over A 3.8-25x, B 2.1-3.0x, C 2.2-3.7x, D 2.6-4.3x.
  - If the states of two arms are needed at once, for instance on two threads: **B** (`pebble-003`). Gain over A 1.80-8.3x, C 1.03-1.22x, D 1.25-1.41x.
- rate: 2 changes in an arm; size: 2,000 variables: **E** (`jpegturbo-009`). Gain over A 422-458x, B 17-18x, C 21-22x, D 10-11x.
  - If the states of two arms are needed at once, for instance on two threads: **D** (`pebble-003`). Gain over A 41-42x, B 1.68-1.69x, C 2.0x.
- rate: 30 changes in an arm; size: 20 variables: **E** (`jpegturbo-009`). Gain over A 1.40-1.42x, B 1.82-1.85x, C 1.50-1.53x, D 1.75-1.77x.
  - If the states of two arms are needed at once, for instance on two threads: **A**. Gain over B 1.30x, C 1.07x, D 1.24-1.25x.
- rate: 30 changes in an arm; size: 200 to 2,000 variables: **E** (`jpegturbo-009`). Gain over A 3.4-22x, B 2.3-3.3x, C 2.2-3.9x, D 2.7-4.8x.
  - If the states of two arms are needed at once, for instance on two threads: **B** (`pebble-003`). Gain over A 1.49-6.8x, C 0.97-1.20x, D 1.18-1.47x.
- Anything else: **D** (`pebble-003`), the best over all measured cases without special needs. Gain over A 0.80-476x. Slower than A in "20 variables, 30 changes in each arm" (compiled for plain x86-64).

## Notes

- See the path `saves-around-each-item` if one state is saved and restored around each item, and nothing is joined.
- See the path `change-element-of-shared-list` if one list is shared, not one for each variable.
- See the path `state-of-a-search-that-branches` if branches are tried one after the other from the same state, and nothing is joined.
- See the path `facts-that-hold-along-branches` if where branches meet, only what holds in both is kept.
- The reference counts were plain numbers, for one thread. Counts that several threads change cost more.
- E notes each value that was really added and takes it out again in reverse order. That works only while sets grow; a removal must be noted too.
