# List passed on to a function

Problem: Hand a list of numbers to a function that only reads it.

Search words: span, iterator

## Versions

- **A**: the list is copied for the call
- **B** `rocksdb-082`: the function gets a pointer and a length

## Go straight to

- size: any: **B** (`rocksdb-082`). Gain over A 2.3-17x.

## Notes

- The list must live and stay unchanged until the function is done. If the function keeps it, it needs a copy.
