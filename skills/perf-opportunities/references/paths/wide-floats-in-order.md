# Wide floats in order

Problem: Bring floating-point numbers of 128 bits, which the processor cannot compare itself, into order: in pairs, in a sort or in a binary search.

Search words: quad precision, integer compare, total order, soft float

## Versions

- **A**: tests for zero and for the two signs, then the sizes are compared; a sort asks twice, for less and for greater
- **B** `sqlite-125`: both patterns are joined to see whether both have a sign; then they are compared as whole numbers, one way or the other
- **C** `eigen-125`: in each comparison both patterns are turned into signed whole numbers that have the same order; then one comparison
- **D** `eigen-125`: the same in a sort, where one comparison gives all three answers: less, equal, greater
- **E** `eigen-125`: the upper 64 bits are turned and compared first, the rest only if they are equal
- **F** `eigen-125`: all numbers of a list are turned into signed whole numbers once; these are sorted, then turned back
- **G** `eigen-125`: a second list with the whole numbers of a sorted list; a search turns only the value it looks for. Takes more memory.

## Go straight to

- use: pairs are compared; shape: numbers of any size, whose upper halves nearly always differ: **E** (`eigen-125`). Gain over A 5.9-6.8x, B 2.9-3.6x, C 1.42-2.1x.
- use: pairs are compared; shape: numbers close together, whose upper halves are often equal: **C** (`eigen-125`). Gain over A 3.0-4.3x, B 2.1-3.0x, E 0.89-1.29x. Slower than E in "1048576 pairs, answers written, between -2 and 2, upper halves often equal: ns per pair" (compiled with AVX-512).
- use: a list is sorted: **F** (`eigen-125`). Gain over A 2.6-3.5x, B 1.53-1.79x, D 1.17-1.40x, E 2.3-3.9x.
- use: places are searched in a sorted list: **E** (`eigen-125`). Gain over A 1.02-2.3x, B 0.99-2.3x, C 1.03-2.5x, G 0.95-2.4x.
- Anything else: **E** (`eigen-125`), the best over all measured cases without special needs. Gain over A 0.83-6.8x. Slower than A in "1000 numbers sorted, between -2 and 2, upper halves often equal: ns per number" (compiled for plain x86-64).

## Notes

- No number may be NaN: test for it before.
- Both zeros count as equal. The whole number is the same for both, so F would turn -0 into 0.
- F needs room for a second list while it sorts; the numbers can also be turned in place.
- Why E is so much faster in a search among numbers of any size is not known.
