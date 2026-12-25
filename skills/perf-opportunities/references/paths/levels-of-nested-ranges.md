# Levels of nested ranges

Problem: Check that each range has a higher level than the ranges around it, when ranges either nest or lie apart.

Search words: sweep, interval, validation

## Versions

- **A**: every pair of ranges is compared
- **B** `wasmtime-004`: the ranges are sorted by start; a stack holds the open ones, and each range is compared only with the nearest around it
- **C** `wasmtime-004`: the same without a stack: each range keeps the number of the nearest one around it
- **D** `duckdb-013`: sorted by start; each range looks at the later ones until one starts behind its end
- **E** `kafka-011`: starts and ends sorted as events; the levels of the open ranges on a stack

## Go straight to

- size: about ten ranges: **D** (`duckdb-013`). Gain over A 2.2-5.4x, B 0.93-1.70x, C 0.69-1.24x, E 1.50-2.7x. Slower than C in "12 ranges, deep, no conflict, per range" (compiled with AVX-512).
- size: hundreds of ranges or more; shape: hardly nested: **D** (`duckdb-013`). Gain over A 12-20x, B 1.08-1.22x, C 0.94-1.05x, E 1.36-1.85x.
- size: hundreds of ranges or more; shape: nested several levels deep: **C** (`wasmtime-004`). Gain over A 11-24x, B 1.03-1.20x, D 1.09-83x, E 1.34-1.89x.
- Anything else: **C** (`wasmtime-004`), the best over all measured cases without special needs. Gain over A 2.9-24x.

## Notes

- B, C and E rely on ranges that never cut each other half, and B to E on no two equal ranges. The time includes the sort.
- E takes a range that starts exactly where another one ends for a range inside it, so sort such ends before the starts.
