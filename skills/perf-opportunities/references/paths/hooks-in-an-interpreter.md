# Hooks in an interpreter

Problem: Tell a watcher about chosen operations of an interpreter, and cost little as long as nobody watches.

Search words: instrumentation, tracing, breakpoint, debugger

## Versions

- **A**: before each operation the loop asks whether somebody watches, and then whether this place is watched
- **B** `dolphin-122`: a bit is set in the watched operations themselves, so that they go to a handler of their own. Not if an operation has no free bit, or its code may not be changed.
- **C** `duckdb-154`: the loop exists twice, with and without the question; one is chosen at the start of a run. Not if watching can be switched on or off while the loop runs.

## Go straight to

- use: nobody watches: **B** (`dolphin-122`). Gain over A 1.11-2.6x, C 1.06-1.30x.
  - If an operation has no free bit, or its code may not be changed: **C** (`duckdb-154`). Gain over A 0.85-2.5x. Slower than A in "nobody watches, 2048 codes, places set before" (compiled for plain x86-64).
    - If watching can be switched on or off while the loop runs: **A**.
- use: one place is watched: **B** (`dolphin-122`). Gain over A 1.39-2.5x, C 1.39-2.5x.
  - If an operation has no free bit, or its code may not be changed: **A**. Gain over C 0.98-1.00x.
- use: all places are watched: **A**. Gain over B 0.58-2.3x, C 0.99-1.01x. Slower than B in "all places, 2048 codes, places set before" (compiled for plain x86-64).
- use: each place is reported once, as for coverage: **B** (`dolphin-122`). Gain over A 2.1-2.2x, C 2.1x.
  - If an operation has no free bit, or its code may not be changed: **A**. Gain over C 0.99-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In B other readers of the code (a printer, a check sum, a copy to disk) see the changed operations.
- If several threads run the same code, B changes it while the others read it: the write must be a single atomic one.
- While nobody watches, the time of A changes a lot from run to run, with the branch prediction of the processor. B and C are steady.
