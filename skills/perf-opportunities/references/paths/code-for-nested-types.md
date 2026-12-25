# Code for nested types

Problem: A generator writes code that copies a value of a nested type; decide where to put the code of an inner type in place and where to call a function for it.

Search words: inlining, code size, recursion

## Versions

- **A**: everything in place, down to the last field. Takes more memory.
- **B** `skia-082`: in place until a budget of 40 layers for each function is spent, from there calls of shared functions
- **C**: a function for every type, a call for every field of such a type
- **D** `skia-082`: from the innermost types outwards: in place if the size times the number of calls is small, or if there is one call only
- **E** `re2-022`: everything in place, but at 2,000 steps the generator starts again with a function for every type

## Go straight to

- shape: small types: **E** (`re2-022`). Gain over A 0.86-1.00x, B 0.89-1.18x, C 1.07-1.84x, D 0.95-2.6x. Slower than A in "small records, 8 numbers: run, per number" (compiled for plain x86-64), B in "small records, 8 numbers: run, per number" (compiled for plain x86-64).
- shape: the same types occur many times inside each other; use: the finished code runs: **A**. Gain over B 1.11-1.40x, C 2.1-6.8x, D 1.24-1.30x, E 2.1-6.9x.
  - If memory is tight: **B** (`skia-082`). Gain over C 1.91-4.9x, D 0.89-1.17x, E 1.87-4.9x. Slower than D in "pair of pair, 14 levels, 16384 numbers: run, per number" (compiled with AVX-512).
- shape: the same types occur many times inside each other; use: the code must be written quickly: **C**. Gain over A 11-117x, B 4.4-5.2x, D 1.67-1.79x, E 4.2-12x.
- shape: many types, each used once or twice: **E** (`re2-022`). Gain over A 1.00x, B 1.28-2.4x, C 2.0-3.7x, D 0.99-5.1x.
- Anything else: **D** (`skia-082`), the best over all measured cases without special needs. Gain over A 0.20-68x. Slower than A in "200 types, each used once or twice, 486 numbers: write the code, per type" (compiled with AVX-512).

## Notes

- The code of A can double with each level of nesting: types that come from others can make it as large as they like. Never do it without a limit.
- A type that contains itself has no end in place; it needs a function.
- The finished code was run by a small loop over steps. In machine code a call costs another share.
