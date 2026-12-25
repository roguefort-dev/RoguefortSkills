# Second operand that repeats

Problem: A compute kernel adds two lists of whole numbers; the second may be shorter and repeat, so its index is a remainder by a length known at run time.

Search words: broadcast, modulo, wrap around, loop unswitching

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: every item takes the remainder of its index
- **B**: a function tests for each item whether the length is full, a power of two or neither, and then takes the index, a mask or the remainder
- **C** `mesen2-010`: the same tests stand once before three separate loops
- **D** `ppsspp-016`: the host makes the tests and takes one of three kernels
- **E** `mimalloc-028`: the remainder is made with a 64-bit reciprocal of the length. Not if the device has no 64-bit whole numbers.

## Go straight to

- shape: each lane handles 16 items in a loop: **A**. Gain over B 2.1-2.2x, C 1.00-1.01x, D 1.00-1.01x, E 0.98-0.99x.
- shape: each lane handles a single item: **A**. Gain over C 1.00x, D 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `divide-by-one-run-time-number` if a processor divides, or the division is most of the work.
- Without the remainder the kernel was not faster here. The test for each item is the one form to avoid.
