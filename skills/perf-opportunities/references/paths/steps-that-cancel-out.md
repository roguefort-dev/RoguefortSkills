# Steps that cancel out

Problem: Plan a conversion between two colour spaces: the list of steps without those that cancel each other.

Search words: peephole, matrix, color management, icc

## Versions

- **A**: all steps are put into a list on the heap; then neighbours that cancel each other are taken out
- **B**: the same with a list of fixed length on the stack
- **C** `skia-030`: the inner step, the matrix, is decided first; if it is not needed, the outer steps are compared directly
- **D** `ppsspp-086`: one test at the start whether both spaces are equal; else the list on the stack is built and cleaned
- **E** `sqlite-084`: the last four pairs and their plans are kept and compared first

## Go straight to

- rate: most pairs have two equal spaces: **D** (`ppsspp-086`). Gain over A 3.5-9.9x, B 2.5-7.0x, C 1.02-1.17x, E 1.75-10x.
- rate: the spaces always differ; use: always the same pair: **E** (`sqlite-084`). Gain over A 4.5-5.4x, B 3.3-4.0x, C 3.5-3.8x, D 3.3-4.0x.
- rate: only the curves differ; use: many pairs: **C** (`skia-030`). Gain over A 1.50-1.57x, B 1.10-1.13x, D 1.12-1.17x, E 1.52-1.60x.
- rate: the matrices differ; use: many pairs: **B**. Gain over A 1.37-1.46x, C 1.10-1.12x, D 1.01-1.08x, E 1.43-1.49x.
- Anything else: **D** (`ppsspp-086`), the best over all measured cases without special needs. Gain over A 1.31-9.9x.

## Notes

- Equal means equal in all numbers, without a tolerance. Two profiles that mean the same with other last digits go the long way, and the result is still right.
- Of the gain of C and D a part comes from the list on the stack: compare with B.
- The kept plans of E cost a comparison with four pairs each time: with more than four pairs in turn nothing is ever found.
