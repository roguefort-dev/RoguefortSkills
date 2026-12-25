# Step that joins two states

Problem: Can one move lead from the present state to one of the earlier states, if each state has a hash that is an exclusive or of its parts?

Search words: zobrist, cuckoo, repetition, chess, reversible

## Versions

- **A**: all moves are made, and each new hash is compared with every earlier one
- **B**: the earlier hashes are sorted first, and each new hash is searched by halves
- **C** `mgba-197`: a small bit filter of the earlier hashes is asked first for each new hash
- **D** `stockfish-018`: the present hash is combined with each earlier one; the difference is looked up in a table of all moves, and a move that is found is checked on the board. Not if the hash is not an exclusive or of parts, or the kinds of moves do not fit into a table.

## Go straight to

- size: any: **D** (`stockfish-018`). Gain over A 3.2-13x, B 7.0-13x, C 3.2-10x.
  - If the hash is not an exclusive or of parts, or the kinds of moves do not fit into a table: **C** (`mgba-197`). Gain over A 1.01-1.52x, B 1.28-2.3x.

## Notes

- See the path `state-seen-before` if the question is whether the present state itself was there before.
- All versions take equal hashes for equal states.
- The table of D has two places for each entry, chosen by different bits of the difference. It is built once.
- A hit in the table is not enough: the moved piece must stand on one of the two squares and the other must be empty. For pieces that slide the squares between must be empty as well; the pieces here jump.
