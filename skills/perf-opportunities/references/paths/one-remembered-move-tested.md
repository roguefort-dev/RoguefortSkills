# One remembered move tested

Problem: Test one remembered chess move: there is one, it was not tried before, it is possible in the present position, and it does not leave the own king open to capture.

Search words: move ordering, legal, hash move, alpha-beta, validate

## Versions

- **A**: all tables are read and the full test for the king runs at the top; then the conditions are asked
- **B** `aeron-017`: each table is read in the branch that uses it, and the test for the king runs only for a possible move; whether there is a move at all is asked last
- **C** `aeron-017` + `mgba-177` + `duckdb-045`: the same, but the two cheap conditions come first: there is a remembered move, and it is not the one tried before

## Go straight to

- size: any: **C** (`aeron-017` + `mgba-177` + `duckdb-045`). Gain over A 1.67-2.6x, B 1.52-1.98x.

## Notes

- See the path `steps-that-must-not-expose-the-king` if all moves of a position are wanted.
- A test may move forward only if it is right without the ones that stood before it.
- The gain of C over B depends on how often there is no remembered move (4 of 10 questions here) or one that was tried already (3 of 10).
