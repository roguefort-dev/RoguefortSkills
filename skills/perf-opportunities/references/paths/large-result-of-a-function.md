# Large result of a function

Problem: Return a large record from a function that chooses between two ways to fill it.

Search words: return value optimization, copy elision, out parameter

## Versions

- **A**: two local records, one for each way; the chosen one is copied to the caller
- **B** `duckstation-272`: one local record that all ways fill and all returns name, so it is built in the place of the caller

## Go straight to

- size: any: **B** (`duckstation-272`). Gain over A 1.56-4.5x.

## Notes

- Look at the machine code: a language may allow this without promising it.
