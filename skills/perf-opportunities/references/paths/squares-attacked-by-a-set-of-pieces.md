# Squares attacked by a set of pieces

Problem: All pieces of a set on a board of 8 x 8 move by the same steps; find the enemies that stand on their target squares.

Search words: bitboard, chess, knight, set-wise

## Versions

- **A**: piece by piece: test the edge of the board, then the target square
- **B**: piece by piece, but a table gives the target squares for each square
- **C** `vectorscan-015` + `simdutf-061`: the set is a word of 64 bits; the pieces at the edge are masked off, and one shift moves all others

## Go straight to

- size: any: **C** (`vectorscan-015` + `simdutf-061`). Gain over A 18-68x, B 7.7-13x.

## Notes

- See the path `many-active-states` if the bits are states of a machine.
- See the path `lone-items-between-two-points` if pieces that move along lines are concerned, and what stands between two squares.
- Without the mask for the edge a piece comes out on the other side of the board, one row further.
