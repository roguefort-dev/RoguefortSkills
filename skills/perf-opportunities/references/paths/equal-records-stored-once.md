# Equal records stored once

Problem: Store the records of the cells of a grid when many of them are equal.

Search words: palette, intern, run-length

## Versions

- **A**: one record for every cell
- **B** `bevy-100`: a hash map over all records; an equal one gives only its number
- **C** `filament-039`: the record is compared with those of the left and the upper cell; an equal one gives only its number

## Go straight to

- order: large areas of equal cells (fewest bytes): **B** (`bevy-100`). Gain over A 16x, C 1.03x.
- order: a few kinds, scattered (fewest bytes): **B** (`bevy-100`). Gain over A 15x, C 16x.
- order: nearly all cells differ (fewest bytes): **A**. Gain over B 1.06x, C 1.06x.

## Notes

- See the path `descriptions-compared-again-and-again` if the aim is to compare faster.
- Not exactly the same result: within the number of a record: each cell finds the same content.
