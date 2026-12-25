# Pointers that may overlap

Problem: A loop multiplies a list by a number behind a pointer and writes to another list; the compiler must assume that the output can overlap the number.

Search words: aliasing, restrict, hoist, local copy

## Versions

- **A**: plain pointers without a promise; the number is read in each step
- **B** `duckstation-226`: the pointers carry the promise that nothing else writes there, `restrict` in C, references in Rust. Not if the output can really overlap the input.
- **C** `ppsspp-065`: the number is read once before the loop. Not if the output can really overlap the input.

## Go straight to

- size: any: **A**. Gain over B 0.83-1.03x, C 0.86-1.03x. Slower than B in "16 items times a number behind a pointer, ns per item" (compiled with AVX-512), C in "16 items times a number behind a pointer, ns per item" (compiled with AVX-512).

## Notes

- See the path `totals-in-a-struct` if the loop writes running totals through a pointer.
- See the path `sums-of-lists-with-different-widths` if the lists have numbers of different widths.
- See the path `recursion-over-a-stack-of-records` if a function calls itself and gets a stack and an index.
- Compilers test at the start of such a simple loop whether the lists overlap, and use vectors if they do not.
- B and C give another result than A if the output does overlap the number.
