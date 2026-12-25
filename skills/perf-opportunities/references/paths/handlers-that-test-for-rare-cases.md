# Handlers that test for rare cases

Problem: Call a handler for each memory read, which must also treat rare cases such as a watched address.

Search words: slow path, watchpoint, emulation

## Versions

- **A**: each handler tests for all rare cases itself
- **B** `snes9x-101`: two tables of handlers, with and without the tests; one test before each call chooses the table
- **C** `snes9x-101`: the table is chosen once for the whole run. Not if a rare case can be switched on inside a run.

## Go straight to

- size: any: **C** (`snes9x-101`). Gain over A 1.08-1.60x, B 1.20-1.28x.
  - If a rare case can be switched on inside a run: **A**. Gain over B 0.75-1.19x. Slower than B in "reads, one size" (compiled for plain x86-64).

## Notes

- The handlers without tests must give the same result for every address that can reach them.
