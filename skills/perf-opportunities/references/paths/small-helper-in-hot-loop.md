# Small helper in hot loop

Problem: Read a long list of numbers of variable length, most of which take one byte, with a small function for each number.

Search words: varint, leb128, cold path, wasm

## Versions

- **A**: the loop calls a function for each number
- **B** `pebble-098`: the body of the function stands in the loop, with the inner loop for longer numbers
- **C** `pebble-111`: the test for one byte stands in the loop, and only longer numbers call the function

## Go straight to

- size: any: **B** (`pebble-098`). Gain over A 1.44-4.5x, C 1.11-1.40x.

## Notes

- See the path `layers-of-functions-as-values` if the functions are passed as values.
- C was slower than B in every run, but it adds only a few bytes at each place. It is the better choice if many places read such numbers.
- None of the three tests the end of the list inside a number or a number that never ends. Data from strangers needs both tests.
- Compilers put small functions into the loop by themselves if they can see them; this is for those that they leave out.
