# Short compare behind a pointer

Problem: Compare keys of 16 bytes with one wanted key inside a loop.

Search words: memcmp, uint128

## Versions

- **A**: a small routine, written in assembly or generated at run time, is called through a pointer for each key
- **B** `pcsx2-055`: the vector compare stands in the loop as an intrinsic

## Go straight to

- size: any: **B** (`pcsx2-055`). Gain over A 2.5-3.1x.

## Notes

- A routine that must be chosen at run time can hold the whole loop instead: then the call is paid once.
