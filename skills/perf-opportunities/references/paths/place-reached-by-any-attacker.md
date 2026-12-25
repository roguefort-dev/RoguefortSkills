# Place reached by any attacker

Problem: On a board of 8 x 8 as a 64-bit set, tell whether any attacker reaches a given place along a free line.

Search words: between, intersection, bitboard, chess

## Versions

- **A**: the exact reach from the place is looked up and compared with the attackers
- **B** `embree-007` + `re2-017`: first the lines on an empty board are compared with the attackers, the exact reach only if one stands there
- **C** `stockfish-010`: for each attacker on a line with the place, the squares between both are taken from a table and must be empty

## Go straight to

- size: up to about 3 attackers: **C** (`stockfish-010`). Gain over A 2.2-2.7x, B 1.17-1.27x.
- size: more attackers: **A**. Gain over B 2.2-2.8x, C 1.65-2.8x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `lone-items-between-two-points` if the single pieces that stand between are wanted.
