# Sums along a walk through a tree

Problem: Walk through a tree of states, each a few items away from its parent, and give the sum over the items for the states that are asked for.

Search words: nnue, accumulator, incremental update, undo

## Versions

- **A**: each state that is asked for adds up all its items
- **B** `rocksdb-051`: every state gets its sum from the one before, asked for or not
- **C** `sqlite-082`: only a state that is asked for gets a sum: from its parent if that has one, else from all items
- **D** `mesen2-152`: the same, but it goes back to the nearest state that has a sum, if this is cheaper than all items
- **E** `mesen2-152` + `stockfish-035`: the same, and after a full computation the parent gets its sum too, by one step back
- **F** `filament-010`: a state that is asked for brings all states on its path up to date, from the last one with a sum down
- **G** `jpegturbo-009`: one single sum follows the walk; on the way back each change is taken back

## Go straight to

- hits: every state is asked for: **B** (`rocksdb-051`). Gain over A 2.6-5.9x, C 0.96-1.16x, D 0.94-1.20x, E 0.94-1.16x, F 0.93-1.18x, G 1.09-1.60x.
- hits: about 30 in 100 states are asked for: **F** (`filament-010`). Gain over A 1.41-4.9x, B 1.06-2.8x, C 1.25-3.9x, D 0.98-1.60x, E 0.98-1.04x, G 1.60-4.1x.
- hits: about 5 in 100 states are asked for; shape: long lines with few branches: **A**. Gain over B 2.6-3.3x, C 0.93-1.05x, D 0.86-1.12x, E 0.88-1.21x, F 1.16-1.63x, G 3.6-4.8x. Slower than D in "1024 numbers, deep walk, 5% asked, 2% need all items" (compiled for plain x86-64), E in "1024 numbers, deep walk, 5% asked, 2% need all items" (compiled for plain x86-64).
- hits: about 5 in 100 states are asked for; shape: many children of one parent: **F** (`filament-010`). Gain over A 1.55-2.8x, B 5.1-11x, C 1.62-3.0x, D 1.47-2.5x, E 1.04-1.16x, G 8.3-16x.
- hits: only small groups of children are asked for, all children of one parent, far below the last sum; shape: groups of 2 to 8 children: **E** (`mesen2-152` + `stockfish-035`). Gain over A 1.08-3.0x, B 1.54-2.3x, C 1.14-3.0x, D 1.24-3.0x, F 1.88-2.7x, G 2.6-3.5x.
- Anything else: **E** (`mesen2-152` + `stockfish-035`), the best over all measured cases without special needs. Gain over A 0.82-6.2x. Slower than A in "64 numbers, deep walk, 5% asked, 2% need all items" (compiled with AVX-512).

## Notes

- See the path `sums-after-the-table-changed` if a table with other weights comes into force.
- See the path `values-passed-down-a-tree` if each node gets a value from its parent and a few nodes changed.
- See the path `sum-of-two-parts-of-which-one-changes` if one of two parts of the sum becomes invalid as a whole because the table of weights changes.
- See the path `rows-added-to-and-taken-from-a-sum` if it is settled which sums are updated, and the loop over the rows is slow.
- The items are whole numbers. With floats, taking an item back leaves errors behind.
- Some steps change the meaning of all items; behind such a step every version needs the full sum.
