# Moves that happen at once

Problem: Carry out a set of moves between places as if all happened at the same time.

Search words: cycle, permutation, parallel copy, phi

## Versions

- **A**: for each step all moves are compared with all others to find a target that nobody reads any more
- **B** `v8-012`: a counter for each place tells how many moves still read it; a move whose target has none left is done at once
- **C** `kfr-044`: chains and cycles are followed from move to move; a bit marks the moves that are done
- **D**: all sources are copied to temporary places, then all targets are written. Not if there are no free places for all values.

## Go straight to

- size: any; use: the time to find the order counts: **D**. Gain over A 2.1-318x, B 2.1-7.6x, C 2.1-7.0x.
  - If there are no free places for all values: **C** (`kfr-044`). Gain over A 0.98-131x, B 0.80-1.36x. Slower than B in "100 moves among 150 places, exchanges in pairs" (compiled for plain x86-64).
- size: any; use: the number of moves counts (fewest moves): **B** (`v8-012`). Gain over D 1.33-2.0x.

## Notes

- A cycle needs one free place, or an exchange.
- The way through temporary places does up to twice the moves: right if a move is cheap, wrong if the moves become code that runs often.
- The versions write the moves in different orders; the values at the end are the same. Each place may be the target of one move only.
- The counter of a place must be able to hold the number of all moves: every move can read the same place.
