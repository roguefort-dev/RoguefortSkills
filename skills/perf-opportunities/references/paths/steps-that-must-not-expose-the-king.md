# Steps that must not expose the king

Problem: List all moves of a chess position that do not leave the own king open to capture.

Search words: pinned, legal moves, bitboard, check, move generation

## Versions

- **A**: every move is played on a copy, and the king is tested afterwards
- **B** `re2-025`: only suspicious moves are played: moves of the king, moves of pinned pieces, and all moves while the king is attacked; the pins are worked out for each move
- **C** `re2-025` + `duckdb-096` + `ppsspp-005`: the same, with pins and attacks worked out once for the position
- **D** `stockfish-011` + `ares-142`: the allowed target squares are worked out first: the line of the pin for a pinned piece, the attacker and the squares before it if the king is attacked; only such moves are made

## Go straight to

- size: any: **D** (`stockfish-011` + `ares-142`). Gain over A 2.3-3.6x, B 1.75-4.5x, C 1.60-3.6x.

## Notes

- See the path `one-remembered-move-tested` if only one move from a table is to be tested.
- Castling, taking in passing and promotion were left out. Taking in passing removes two pieces from one row and needs a test of its own.
- For a move of the king take the king off the board before the attacks are worked out, or it hides the square behind it.
