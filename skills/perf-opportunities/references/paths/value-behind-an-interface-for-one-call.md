# Value behind an interface for one call

Problem: Pass a small value to a function that takes any type behind an interface (a table of functions).

Search words: boxing, escape analysis, virtual call, generic

## Versions

- **A**: the value is copied into a block of its own on the heap, and the function gets that block
- **B** `pebble-055`: the function gets a pointer to the value where it lies

## Go straight to

- size: any: **B** (`pebble-055`). Gain over A 1.82-1.99x.

## Notes

- See the path `one-value-for-a-function-that-takes-a-list` if the function takes a list.
- The value must live and stay in its place until the function has returned. If the function keeps it, the copy is needed.
- Freed blocks were used again here. A slower memory manager makes A worse.
