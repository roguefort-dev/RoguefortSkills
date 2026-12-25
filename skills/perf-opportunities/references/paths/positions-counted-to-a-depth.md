# Positions counted to a depth

Problem: Count all sequences of moves of a game down to a given depth.

Search words: recursion, perft, chess

## Versions

- **A**: every move is made, the position is entered down to depth zero, where it counts as one, and the move is taken back
- **B** `stockfish-017`: one level earlier the length of the list of moves is returned
- **C** `stockfish-017` + `ppsspp-137`: at the last level no list is made: the bits of the target squares are counted for each piece
- **D** `stockfish-017` + `ppsspp-137`: the same, and counts already found are kept in a table by position and depth. Takes more memory.

## Go straight to

- size: a depth of 2 or 3 moves: **C** (`stockfish-017` + `ppsspp-137`). Gain over A 14-21x, B 2.2-3.2x, D 1.07-1.12x.

## Notes

- See the path `recursion-over-a-stack-of-records` if the recursion passes an index into a stack of records.
- Depth zero needs an answer of its own in the versions that stop earlier.
- The kept counts did not pay at these depths; a deeper count meets the same position more often, which was not measured. Two positions with the same hash would give a wrong count.
- The list must hold only allowed moves. If a move can turn out to be forbidden after it was made, as with a king left in check, the last level cannot be counted by the length of the list. Counting target squares also needs exactly one move for each square and piece.
