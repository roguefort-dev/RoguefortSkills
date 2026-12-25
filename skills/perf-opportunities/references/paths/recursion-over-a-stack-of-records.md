# Recursion over a stack of records

Problem: A recursion works on a stack of records and reads the records of the two levels above.

Search words: aliasing, hoist, reload, local copy

## Versions

- **A**: the stack and an index are passed; each access tests the bounds
- **B**: the same without the tests. Goes wrong for some inputs.
- **C** `mgba-017`: the pointer to the current record is passed; the next level gets the pointer plus one. Goes wrong for some inputs.

## Go straight to

- size: about 10 levels of small records:
  - Compiled for plain x86-64: **A**. Gain over B 1.00x, C 0.92x.
  - Compiled with AVX-512 allowed: **C** (`mgba-017`). Gain over A 1.10x, B 1.07x.
    - If the input is not known to be harmless: **A**.

## Notes

- See the path `positions-counted-to-a-depth` if the last level only counts.
- See the path `pointers-that-may-overlap` if a plain loop reads a number behind a pointer.
- See the path `totals-in-a-struct` if a plain loop adds to totals behind a pointer.
- Leave spare records in front of the first level and behind the deepest one, because nothing tests the bounds any more.
- The gain of the pointer is small and about the same in both builds; their targets differ only because it lies at the limit from which a version counts as better.
