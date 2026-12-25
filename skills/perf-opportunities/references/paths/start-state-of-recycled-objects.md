# Start state of recycled objects

Problem: Objects of two cache lines come from a pool, and a few of their fields must hold start values when one is taken; one of the fields lies in the second line.

Search words: object pool, free list, mbuf, constructor, reset

## Versions

- **A**: whoever takes an object sets the fields
- **B**: whoever gives an object back sets all of them, without a test
- **C** `dpdk-100`: free objects always hold the start values; the return tests each field and writes those that differ
- **D** `dpdk-100`: the same, but the return looks at the second line only if a field of the first line (the number of parts) says that something is there. Not if the field in the second line can change while the number of parts still has its start value.
- **E** `haproxy-049`: the fields are moved into the first line; whoever takes an object sets them. Needs a storage order of its own.

## Go straight to

- use: the time to take objects counts, as in a receiver that must keep up: **C** (`dpdk-100`). Gain over A 1.80-1.98x, B 1.00-1.01x, D 0.98-1.00x, E 1.31-1.49x.
- use: the time to take, use and return an object counts: **D** (`dpdk-100`). Gain over A 1.08-1.26x, B 1.10-1.26x, C 1.09-1.22x, E 1.08-1.14x.
  - If the field in the second line can change while the number of parts still has its start value:
    - Compiled for plain x86-64: **A**. Gain over B 0.97-1.04x, C 0.97-1.02x, E 0.88-1.01x. Slower than E in "taking, use and return, 1024 objects, the use reads the first line" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **C** (`dpdk-100`). Gain over A 1.02-1.10x, B 1.00-1.01x, E 0.92-1.01x.
- Anything else: **C** (`dpdk-100`), the best over all measured cases without special needs. Gain over A 0.98-1.98x.

## Notes

- In B to D every way back into the pool must leave the start values, also for new objects and after errors. A test build can check them when an object is taken.
- Two in a hundred objects got a changed field here. If most objects do, the tests save nothing.
- D can be joined with the layout of E; that was not measured.
