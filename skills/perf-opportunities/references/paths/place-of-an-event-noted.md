# Place of an event noted

Problem: Note for each event at which place of the program it happened, 20 calls deep, for a report that is rarely made.

Search words: stack trace, unwind

## Versions

- **A**: the stack is walked and turned into names and lines at once
- **B** `netty-174`: the stack is walked and only the addresses are kept; names are looked up when a report is made
- **C** `netty-174`: a number for the place, known to the compiler. Not if the report must name the callers.

## Go straight to

- size: any: **C** (`netty-174`). Gain over A 1048-1105x, B 70-72x.
  - If the report must name the callers: **B** (`netty-174`). Gain over A 15x.

## Notes

- The report itself was not timed: with B it costs then what A costs at each event.
- Not exactly the same result: within what the report can say: A and B name all callers, C only the place itself.
