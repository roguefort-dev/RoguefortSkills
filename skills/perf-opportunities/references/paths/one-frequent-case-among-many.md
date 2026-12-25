# One frequent case among many

Problem: Handle a list of items of a dozen kinds with a few instructions for each; one kind is more frequent than the others.

Search words: branch prediction, sort by type, jump table

## Versions

- **A**: a switch over the kind, which the compiler makes into a table of addresses
- **B** `nginx-089` + `dolphin-047`: the frequent kind is tested before the switch
- **C** `aeron-075`: a chain of tests, the most frequent kind first
- **D** `mgba-010`: the items are put in order by kind first, with one counting pass; then each kind has a loop of its own. Not if the items must be handled in the order of the list.

## Go straight to

- rate: the frequent kind has at most about half of the items: **D** (`mgba-010`). Gain over A 1.29-4.0x, B 1.28-4.0x, C 1.33-4.2x.
  - If the items must be handled in the order of the list: **A**. Gain over B 0.97-1.13x, C 0.98-1.08x.
- rate: the frequent kind has 80 in 100 items or more: **A**. Gain over B 0.99-1.91x, C 1.00-1.32x, D 0.96-2.8x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- With one kind at nearly all items, the times of A and B changed a lot from run to run with the same code. Neither was better in a lasting way, so measure in the program itself.
- The processor guesses from the last items where the switch will go, which is why a test in front of the switch adds little here.
- D needs memory for a copy of the items.
