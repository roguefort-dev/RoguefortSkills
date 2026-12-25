# Mostly simple entries in a list

Problem: Go through a list of entries of 16 bytes: a few plain steps for most of them, a general function for an entry in which one of two rare conditions holds.

Search words: fast path, unlikely, batch test, branch

## Versions

- **A**: two tests and branches for each entry
- **B**: the two fields are joined with OR, one test for each entry
- **C** `opus-030`: the fields of four entries are joined and tested once; if one is rare, these four are handled one by one
- **D** `opus-030`: the same, but after a rare entry five groups are handled one by one
- **E** `opus-030`: the same as C with groups of 16
- **F** `mgba-153`: all entries are handled as simple ones, the places of the rare ones are noted without a branch, and these are done again. Not if the plain steps do harm to a rare entry, or the entries must be handled in order.

## Go straight to

- rate: up to 1 rare entry in 100, or rare entries in long runs: **C** (`opus-030`). Gain over A 1.09-1.17x, B 1.01-1.08x, D 1.00-1.04x, E 0.98-1.20x, F 1.43-1.88x.
- rate: about 1 rare entry in 10, scattered: **B**. Gain over A 1.47-1.49x, C 1.45-1.62x, D 1.17-1.18x, E 1.99-2.0x, F 1.63-1.74x.
- rate: about half of the entries are rare, without a pattern: **F** (`mgba-153`). Gain over A 1.21x, B 1.31-1.32x, C 1.13-1.17x, D 1.28-1.33x, E 1.36-1.38x.
  - If the plain steps do harm to a rare entry, or the entries must be handled in order: **A**. Gain over B 1.08-1.09x, C 0.93-0.97x, D 1.05-1.10x, E 1.12-1.14x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.92-1.49x.

## Notes

- See the path `one-frequent-case-among-many` if there are a dozen kinds of items.
- B is nearly as fast as C with few rare entries, and better when they are scattered: take B if the rate is not known.
- C, D and E need a list length that is a multiple of the group, or a loop for the rest.
- F reads the rare entries a second time, so the result must go to another place than the entries.
- F is adapted: `mgba-153` clears a whole record and then sets its few other fields.
