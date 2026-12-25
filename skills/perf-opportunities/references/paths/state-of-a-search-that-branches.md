# State of a search that branches

Problem: Try several branches one after the other, each of which adds some entries to a long list of linked entries, and start each branch from the same state.

Search words: undo, trail, linked list, backtracking, truncate

## Versions

- **A**: a copy of everything for each branch: each entry in a heap block of its own, and a hash map from the key to the entry
- **B** `croaring-075`: the entries stand in one array and refer to each other by number; each branch gets a block copy
- **C** `croaring-075` + `hashbrown-052`: the same, but the copy goes into the arrays of the branch before. Not if the branches run side by side or a state is needed after its branch.
- **D** `pebble-003`: the first state is only read; a branch has a small layer of its own for new and changed entries and looks there first
- **E** `jpegturbo-009`: one state; each place that a branch writes is noted with its old value and put back after the branch. Not if the branches run side by side or a state is needed after its branch.
- **F** `luajit-116`: one state; after a branch the arrays are cut to their old length. Not if the branches run side by side or a state is needed after its branch. Not if a branch changes entries that were there before.
- **G** `luajit-116` + `jpegturbo-009`: the arrays are cut to their old length, and only old values of changed older entries are noted. Not if the branches run side by side or a state is needed after its branch.

## Go straight to

- size: a branch adds a twentieth of the entries or more; use: older entries stay as they are: **G** (`luajit-116` + `jpegturbo-009`). Gain over A 10-14x, B 1.72-2.6x, C 1.22-1.24x, D 4.6-5.4x, E 1.27-1.68x, F 0.99-1.04x.
  - If the branches run side by side or a state is needed after its branch: **B** (`croaring-075`). Gain over A 5.6-6.0x, D 1.80-3.0x.
- size: a branch adds a twentieth of the entries or more; use: older entries are changed too: **G** (`luajit-116` + `jpegturbo-009`). Gain over A 6.9-9.9x, B 1.36-1.82x, C 1.02-1.09x, D 3.7-4.9x, E 1.10-1.62x.
  - If the branches run side by side or a state is needed after its branch: **B** (`croaring-075`). Gain over A 5.0-5.4x, D 2.0-3.5x.
- size: a branch adds far less than the state holds; use: older entries stay as they are:
  - Compiled for plain x86-64: **F** (`luajit-116`). Gain over A 233-13062x, B 55-3071x, C 28-1535x, D 2.4-4.3x, E 1.44-1.78x, G 0.99-1.54x.
    - If the branches run side by side or a state is needed after its branch: **D** (`pebble-003`). Gain over A 71-5451x, B 15-1282x.
  - Compiled with AVX-512 allowed: **G** (`luajit-116` + `jpegturbo-009`). Gain over A 206-12834x, B 47-2882x, C 24-1438x, D 2.5-4.5x, E 1.24-1.96x, F 0.84-1.18x. Slower than F in "200000 entries, 500 added" (compiled with AVX-512).
    - If the branches run side by side or a state is needed after its branch: **D** (`pebble-003`). Gain over A 74-5192x, B 15-1166x.
- size: a branch adds far less than the state holds; use: older entries are changed too: **G** (`luajit-116` + `jpegturbo-009`). Gain over A 152-8142x, B 34-1704x, C 18-854x, D 1.36-3.7x, E 1.40-1.95x.
  - If the branches run side by side or a state is needed after its branch: **D** (`pebble-003`). Gain over A 65-4425x, B 13-967x.
- Anything else: **D** (`pebble-003`), the best over all measured cases without special needs. Gain over A 1.42-5451x.

## Notes

- See the path `saves-around-each-item` if the state is a record of fixed size that is saved and restored around drawing commands.
- See the path `state-handed-down-a-tree` if the state is a set that grows on the way down a tree.
- See the path `state-changed-and-put-back` if the state is small and a few numbers in it change at each step.
- See the path `sets-that-follow-branches` if the arms of a branch meet again and their sets are joined.
- Fill the arrays of the last copy again by hand in C: in Rust the derived clone_from of a struct makes a new copy.
- Memory of freed copies was kept for the next one here. With an allocator that gives large blocks back to the system each copy in B costs more.
- The heads of the hash table are part of the state: cutting the list back must also put back the heads that pointed to the removed entries.
- B to G find the last entry of a key in an array, so the keys must be small numbers. With other keys the map must be copied, layered or put back as well.
- F and G are equally fast where older entries stay as they are: which one is ahead changes with the build.
