# Object with room for the most

Problem: Make a short-lived object that holds a list of numbers whose greatest length is known.

Search words: small buffer, flexible array, capacity, inline storage

## Versions

- **A**: the object holds a list on the heap
- **B** `dolphin-078`: the object holds an array for the greatest length and a count. Takes more memory.

## Go straight to

- size: any: **B** (`dolphin-078`). Gain over A 1.12-3.2x.
  - If memory is tight: **A**.

## Notes

- See the path `short-scratch-in-each-call` for working memory of a function.
- Do not clear the array when the object is made: only the first entries up to the count are valid.
- Each push needs a check against the greatest length.
- Copying or keeping many such objects costs the whole array. This was not timed.
