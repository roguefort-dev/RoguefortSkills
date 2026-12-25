# Counter read in another unit

Problem: A counter is read in every step in another unit than the one in which it is stored, and it changes rarely.

Search words: unit conversion, tick, clock

## Versions

- **A**: the counter is multiplied and divided at each reading
- **B** `ares-097`: the counter is stored in the unit of the reader; the factor is applied where it changes

## Go straight to

- rate: one change in about 64 readings: **B** (`ares-097`). Gain over A 3.2x.

## Notes

- If the division cuts something off, the sum of the converted steps can differ from the converted sum: keep the exact numerator or make sure that each step divides evenly.
