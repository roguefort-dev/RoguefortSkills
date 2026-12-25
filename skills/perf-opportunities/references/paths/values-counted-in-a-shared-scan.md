# Values counted in a shared scan

Problem: Several callers use one scan for the ends of records, but only one of them also wants the number of values in them.

Search words: optional, side result, specialization, callback, popcount

## Versions

- **A**: the shared scan always counts the values too
- **B** `arrow-041`: the scan finds the ends only; the caller that needs the count makes it in a loop of its own
- **C**: the scan finds the ends only, and all callers count for themselves

## Go straight to

- size: any: **B** (`arrow-041`). Gain over A 1.48-2.5x, C 0.97-1.06x.

## Notes

- See the path `records-in-repetition-levels` if only the ends are wanted.
