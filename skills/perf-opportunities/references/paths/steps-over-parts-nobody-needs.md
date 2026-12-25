# Steps over parts nobody needs

Problem: Send the functions of a program through several costly steps; only those that can be reached from the start are wanted in the end.

Search words: dead code, reachability, linker, liveness

## Versions

- **A** `curl-108`: all functions go through all steps, and unreached ones are removed at the end
- **B**: before the steps the functions are removed that no other one names
- **C** `ispc-033`: before the steps a walk from the roots marks everything that can be reached, and only that goes on

## Go straight to

- rate: at most half of the functions are reached: **C** (`ispc-033`). Gain over A 1.64-57x, B 1.53-37x.
- rate: all functions are reached: **A** (`curl-108`). Gain over B 1.01-1.04x, C 1.00x.
- Anything else: **C** (`ispc-033`), the best over all measured cases without special needs. Gain over A 1.00-57x.

## Notes

- See the path `unused-items-in-chains` for ways to find the unused parts when one that goes leaves others unused.
- The list of roots must be complete: entry points, exported functions, and everything whose address is taken or whose name is put together at run time.
- B keeps two unneeded functions that call each other, and everything they name.
