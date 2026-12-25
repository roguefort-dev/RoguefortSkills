# Totals in a struct

Problem: A loop writes a list and adds to totals that live in a struct behind a pointer.

Search words: aliasing, local copy, accumulator, hoist

## Versions

- **A**: the totals in the struct are read and written in each step
- **B** `duckstation-226`: the pointers carry the promise that nothing else writes there, `restrict` in C, references in Rust. Not if the output can really overlap the struct.
- **C** `ppsspp-065`: the totals are copied into local variables, and written back once after the loop. Not if the output can really overlap the struct.

## Go straight to

- size: any: **B** (`duckstation-226`). Gain over A 1.18-24x, C 0.99-1.01x.
  - If the output can really overlap the struct: **A**.

## Notes

- See the path `pointers-that-may-overlap` if the loop only reads through a second pointer.
- See the path `recursion-over-a-stack-of-records` if the function calls itself for the next level.
- Write a largest value as a maximum without a condition. A store into the struct that stands behind an `if` kept a compiler from vectors, even with the promise.
