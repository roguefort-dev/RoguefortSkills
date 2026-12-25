# Place of a short side path

Problem: Generated code has a few instructions that run only if a condition holds.

Search words: predication, conditional move, if-conversion

## Versions

- **A**: they stand far away in the cold area; a branch goes there and a jump comes back
- **B** `dolphin-290`: they stand in line, and a short branch skips them

## Go straight to

- rate: any share of the cases needs them; size: about three instructions: **B** (`dolphin-290`). Gain over A 1.00-2.5x.

## Notes

- Long pieces that hardly ever run still belong into the cold area: they would push hot code out of the instruction cache, which this timing does not show.
