# Lone items between two points

Problem: On a board of 8 x 8 as a 64-bit set, find the pieces that stand alone between the king and an attacker on the same line.

Search words: pinned, set bits, bitboard, chess

## Versions

- **A**: the reach of the king is looked up, the first pieces are taken away, and the reach is looked up again
- **B** `embree-007` + `re2-017`: the same, but only if some attacker stands on an open line of the king at all
- **C** `stockfish-010`: for each attacker on a line with the king, the pieces between both are taken from a table and counted
- **D** `stockfish-010` + `blake3-018`: the same, but the test for a single piece is x AND (x - 1)

## Go straight to

- size: any: **C** (`stockfish-010`). Gain over A 1.19-3.9x, B 1.25-2.7x, D 0.97-1.08x.

## Notes

- See the path `place-reached-by-any-attacker` if the question is only whether an attacker reaches the king.
- See the path `none-one-or-several-members` for the test on a single piece alone.
- See the path `squares-attacked-by-a-set-of-pieces` if the pieces move by fixed steps, and nothing in between can stop them.
