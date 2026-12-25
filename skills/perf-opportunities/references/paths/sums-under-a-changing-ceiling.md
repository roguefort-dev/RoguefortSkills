# Sums under a changing ceiling

Problem: Add two small numbers and limit the sum to a ceiling that changes now and then.

Search words: clamp, saturating, min/max, conditional move, hdr

## Versions

- **A**: a comparison and a branch for each sum, in a loop that the compiler cannot put into lanes
- **B**: the same comparison in a plain loop over arrays, without a branch or a call, which the compiler puts into lanes. Not if the loop does other work that keeps the compiler from using lanes.
- **C** `snes9x-032`: a table of 64 limited sums, made again whenever the ceiling changes; one sum after another
- **D**: the smaller of sum and ceiling, chosen without a branch, one sum after another

## Go straight to

- size: any: **B**. Gain over A 16-55x, C 4.5-17x, D 4.4-17x.
  - If the loop does other work that keeps the compiler from using lanes: **D**. Gain over A 3.0-3.7x, C 0.98-1.06x.

## Notes

- See the path `sums-limited-to-a-byte` if the limit is always that of a byte.
- Both numbers have 5 bits here, so a sum never leaves the table. For wider numbers the table must grow.
- Where no lanes can be used, C and D were equally fast; D needs no table.
